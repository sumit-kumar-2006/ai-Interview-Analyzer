import os
import re
import sys
import shutil
import logging
import subprocess
import tempfile
import torch
from typing import Optional, Dict, Any, Tuple, List
from faster_whisper import WhisperModel

logger = logging.getLogger(__name__)

MODEL_NAME = os.getenv("WHISPER_MODEL", "small")
_whisper_model = None


def _find_ffmpeg() -> Optional[str]:
    """Locate ffmpeg executable on PATH or standard project/Windows location."""
    env_path = os.getenv("FFMPEG_PATH")
    if env_path and os.path.exists(env_path):
        return env_path
    found = shutil.which("ffmpeg")
    if found:
        return found
    win_default = r"D:\ffmpeg\bin\ffmpeg.exe"
    if os.path.exists(win_default):
        return win_default
    return None


def _preprocess_audio_for_whisper(audio_path: str) -> Tuple[str, bool]:
    """
    Converts and conditions real audio files into clean 16 kHz mono 16-bit PCM WAV
    for optimal Whisper recognition (removes sub-80Hz rumble and normalizes mic gain).
    Returns (path_to_use, is_temporary_file).
    """
    if not audio_path or not os.path.exists(audio_path):
        return audio_path, False

    if os.getenv("WHISPER_AUDIO_PREPROCESS", "true").lower() == "false":
        return audio_path, False

    ffmpeg_bin = _find_ffmpeg()
    if not ffmpeg_bin:
        return audio_path, False

    fd, out_path = tempfile.mkstemp(prefix="whisper_clean_", suffix=".wav")
    os.close(fd)

    try:
        cmd = [
            ffmpeg_bin,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            audio_path,
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-af",
            "highpass=f=80,lowpass=f=7600,dynaudnorm=f=150:g=15:p=0.9:m=8",
            "-c:a",
            "pcm_s16le",
            out_path,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        if proc.returncode == 0 and os.path.exists(out_path) and os.path.getsize(out_path) > 44:
            return out_path, True
    except Exception as e:
        logger.debug("Audio preprocessing skipped (%s); using raw audio.", e)

    try:
        if os.path.exists(out_path):
            os.remove(out_path)
    except OSError:
        pass
    return audio_path, False


def _clean_transcript_text(text: str) -> str:
    """Normalizes spacing and sentence punctuation for clean readable transcripts."""
    if not text:
        return ""
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return ""

    # Remove extraneous spaces before punctuation
    cleaned = re.sub(r"\s+([,.;:?!])", r"\1", cleaned)
    # Ensure a space after comma/semicolon/question/exclamation when directly followed by alphanumeric
    cleaned = re.sub(r"([,;?!])([A-Za-z0-9])", r"\1 \2", cleaned)
    # Ensure sentence boundary space after period followed by a capital letter word (preserves Node.js / 3.11)
    cleaned = re.sub(r"([a-z0-9])\.([A-Z][a-z])", r"\1. \2", cleaned)

    # Capitalize leading alphabetic character
    if cleaned[0].islower():
        cleaned = cleaned[0].upper() + cleaned[1:]

    # Ensure terminal punctuation on multi-word sentences
    if len(cleaned.split()) >= 3 and cleaned[-1] not in ".!?":
        cleaned += "."

    return cleaned


class FasterWhisperWrapper:
    """
    High-performance wrapper around faster-whisper CTranslate2 model.
    Loads model once according to WHISPER_MODEL and WHISPER_LANGUAGE environment variables.
    Uses 16kHz mono ffmpeg speech conditioning, Silero VAD filtering, beam search decoding,
    temperature=0, condition_on_previous_text=False, and segment-level hallucination filtering.
    """
    def __init__(self, model_size: Optional[str] = None):
        self.model_size = model_size or os.getenv("WHISPER_MODEL", "small")
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        # fp16=False on CPU: use int8 quantization; on cuda use float16
        default_compute = "float16" if self.device == "cuda" else "int8"
        self.compute_type = os.getenv("WHISPER_COMPUTE_TYPE") or default_compute
        default_threads = min(6, max(1, (os.cpu_count() or 4) // 2))
        self.cpu_threads = int(os.getenv("WHISPER_CPU_THREADS", str(default_threads)))

        logger.info(
            "Loading faster-whisper (%s) on %s with %s quantization (threads=%d)...",
            self.model_size, self.device, self.compute_type, self.cpu_threads
        )
        print(f"Loading faster-whisper ({self.model_size}) on {self.device} with {self.compute_type} quantization...")
        try:
            self.model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=self.compute_type,
                cpu_threads=self.cpu_threads if self.device == "cpu" else 0,
                local_files_only=True,
            )
        except Exception:
            self.model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=self.compute_type,
                cpu_threads=self.cpu_threads if self.device == "cpu" else 0,
            )
        logger.info("faster-whisper model loaded.")
        print("faster-whisper model loaded.")

    def transcribe(
        self,
        audio_path: str,
        beam_size: Optional[int] = None,
        initial_prompt: Optional[str] = None,
        language: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Transcribes the given audio file with optional 16kHz speech preprocessing,
        Silero VAD filtering, beam search decoding, deterministic temperature=0,
        conditioned context disabled, technical vocabulary hints via initial_prompt,
        and segment-level hallucination filtering.
        """
        lang = language or os.getenv("WHISPER_LANGUAGE", "en")
        effective_beam = beam_size if beam_size is not None else int(os.getenv("WHISPER_BEAM_SIZE", "5"))
        use_vad = os.getenv("WHISPER_VAD_FILTER", "true").lower() != "false"

        transcribe_args: Dict[str, Any] = {
            "beam_size": effective_beam,
            "best_of": max(effective_beam, 5),
            "patience": 1.0,
            "temperature": 0.0,
            "condition_on_previous_text": False,
            "language": lang,
            "compression_ratio_threshold": 2.4,
            "log_prob_threshold": -1.0,
            "no_speech_threshold": 0.6,
            "repetition_penalty": 1.05,
            "no_repeat_ngram_size": 3,
        }
        if use_vad:
            transcribe_args["vad_filter"] = True
            transcribe_args["vad_parameters"] = {
                "threshold": 0.35,
                "min_speech_duration_ms": 200,
                "min_silence_duration_ms": 600,
                "speech_pad_ms": 400,
            }
        if initial_prompt:
            transcribe_args["initial_prompt"] = initial_prompt
        transcribe_args.update(kwargs)

        processed_path, is_temp = _preprocess_audio_for_whisper(audio_path)
        try:
            audio_input = processed_path
            try:
                import av
                import numpy as np
                with av.open(processed_path, mode="r") as container:
                    resampler = av.audio.resampler.AudioResampler(format="fltp", layout="mono", rate=16000)
                    chunks = []
                    for frame in container.decode(audio=0):
                        for resampled in resampler.resample(frame):
                            chunks.append(resampled.to_ndarray().reshape(-1))
                    for flushed in resampler.resample(None):
                        chunks.append(flushed.to_ndarray().reshape(-1))
                    if chunks:
                        audio_input = np.concatenate(chunks).astype(np.float32)
            except Exception as decode_err:
                logger.warning("Direct PyAV decode fallback to file path: %s", decode_err)
                audio_input = processed_path

            segments, info = self.model.transcribe(audio_input, **transcribe_args)
            seg_list = []
            text_parts = []
            dropped_segments = 0

            for s in segments:
                no_speech_prob = float(getattr(s, "no_speech_prob", 0.0))
                avg_logprob = float(getattr(s, "avg_logprob", 0.0))

                # Hallucination guard: drop segment if silence or low confidence hallucination
                if no_speech_prob > 0.6 and avg_logprob < -1.0:
                    dropped_segments += 1
                    continue

                clean_text = s.text.strip() if s.text else ""
                if clean_text:
                    text_parts.append(clean_text)
                seg_list.append({
                    "start": float(s.start),
                    "end": float(s.end),
                    "text": clean_text,
                    "no_speech_prob": no_speech_prob,
                    "avg_logprob": avg_logprob
                })

            full_text = _clean_transcript_text(" ".join(text_parts))
            status = "success" if full_text and seg_list else "no_speech"

            return {
                "text": full_text,
                "segments": seg_list,
                "language": getattr(info, "language", lang),
                "duration": getattr(info, "duration", 0.0),
                "status": status,
                "dropped_segments": dropped_segments
            }
        finally:
            if is_temp and processed_path and os.path.exists(processed_path):
                try:
                    os.remove(processed_path)
                except OSError:
                    pass


def get_whisper_model() -> FasterWhisperWrapper:
    """Singleton getter for faster-whisper model."""
    global _whisper_model
    if _whisper_model is None:
        _whisper_model = FasterWhisperWrapper(os.getenv("WHISPER_MODEL", "small"))
    return _whisper_model


def parse_whisper_result(result: Optional[Dict[str, Any]]) -> Tuple[str, bool]:
    """
    Inspects Whisper's transcription result and segment metrics to detect
    silent, hallucinated, or empty recordings.

    Returns:
        tuple: (transcript: str, speech_detected: bool)
    """
    if not result:
        return "", False

    if result.get("status") == "no_speech":
        return "", False

    raw_text = result.get("text", "").strip()
    segments = result.get("segments", [])

    if not raw_text or not segments:
        return "", False

    # Inspect no_speech_prob and avg_logprob across segments
    no_speech_probs = [seg.get("no_speech_prob", 0.0) for seg in segments]
    logprobs = [seg.get("avg_logprob", -0.3) for seg in segments if "avg_logprob" in seg]
    avg_no_speech = sum(no_speech_probs) / len(no_speech_probs) if no_speech_probs else 0.0
    avg_logprob = sum(logprobs) / len(logprobs) if logprobs else -0.3

    words = [w for w in raw_text.split() if w.strip()]
    if len(words) == 0:
        return "", False

    # Reject if high silence probability overall, unless clear high-confidence multi-word speech
    if avg_no_speech > 0.65:
        return "", False
    if avg_no_speech > 0.5 and (len(words) < 3 or avg_logprob < -0.7):
        return "", False

    if len(segments) == 1 and segments[0].get("no_speech_prob", 0.0) > 0.6 and avg_logprob < -0.7:
        return "", False

    return raw_text, True


def transcribe_audio(
    audio_path: str,
    whisper_model: Optional[Any] = None,
    initial_prompt: Optional[str] = None,
    language: Optional[str] = None
) -> Tuple[str, bool]:
    m = whisper_model if whisper_model is not None else get_whisper_model()
    result = m.transcribe(audio_path, initial_prompt=initial_prompt, language=language)
    return parse_whisper_result(result)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("python speech/transcribe.py <audio_file>")
        sys.exit(1)

    audio_path = sys.argv[1]

    print("\n========================================")
    print("       FASTER-WHISPER SPEECH TO TEXT")
    print("========================================")
    print("Audio:", audio_path)
    print("\nTranscribing...")

    transcript, speech_detected = transcribe_audio(audio_path)

    print("\n========================================")
    print("TRANSCRIPT")
    print("========================================")
    print("Speech Detected:", speech_detected)
    print("Text:", transcript)
    print("========================================")
