import os
import sys
import torch
from typing import Optional, Dict, Any, Tuple, List
from faster_whisper import WhisperModel

MODEL_NAME = os.getenv("WHISPER_MODEL", "small")
_whisper_model = None


class FasterWhisperWrapper:
    """
    High-performance wrapper around faster-whisper CTranslate2 model.
    Loads model once according to WHISPER_MODEL and WHISPER_LANGUAGE environment variables.
    Enforces temperature=0, condition_on_previous_text=False, and fp16=False on CPU (int8).
    Applies hallucination guard: drops segments with no_speech_prob > 0.6 and avg_logprob < -1.0.
    """
    def __init__(self, model_size: Optional[str] = None):
        self.model_size = model_size or os.getenv("WHISPER_MODEL", "small")
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        # fp16=False on CPU: use int8 quantization; on cuda use float16
        self.compute_type = "float16" if self.device == "cuda" else "int8"
        print(f"Loading faster-whisper ({self.model_size}) on {self.device} with {self.compute_type} quantization...")
        self.model = WhisperModel(self.model_size, device=self.device, compute_type=self.compute_type)
        print("faster-whisper model loaded.")

    def transcribe(
        self,
        audio_path: str,
        beam_size: int = 1,
        initial_prompt: Optional[str] = None,
        language: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Transcribes the given audio file with deterministic decoding (temperature=0),
        conditioned context disabled, technical vocabulary hints via initial_prompt,
        and segment-level hallucination filtering.
        """
        lang = language or os.getenv("WHISPER_LANGUAGE", "en")
        transcribe_args = {
            "beam_size": beam_size,
            "temperature": 0.0,
            "condition_on_previous_text": False,
            "language": lang,
        }
        if initial_prompt:
            transcribe_args["initial_prompt"] = initial_prompt
        transcribe_args.update(kwargs)

        segments, info = self.model.transcribe(audio_path, **transcribe_args)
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

        full_text = " ".join(text_parts).strip()
        status = "success" if full_text and seg_list else "no_speech"

        return {
            "text": full_text,
            "segments": seg_list,
            "language": getattr(info, "language", lang),
            "duration": getattr(info, "duration", 0.0),
            "status": status,
            "dropped_segments": dropped_segments
        }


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

    # Inspect no_speech_prob across segments
    no_speech_probs = [seg.get("no_speech_prob", 0.0) for seg in segments]
    avg_no_speech = sum(no_speech_probs) / len(no_speech_probs) if no_speech_probs else 0.0

    if avg_no_speech > 0.5:
        return "", False

    if len(segments) == 1 and segments[0].get("no_speech_prob", 0.0) > 0.6:
        return "", False

    words = [w for w in raw_text.split() if w.strip()]
    if len(words) == 0:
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
