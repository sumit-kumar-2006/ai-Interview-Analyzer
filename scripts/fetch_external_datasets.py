"""
Fetch and inspect candidate Hugging Face and Kaggle datasets into data/external/.
Does not fabricate anything if a download is blocked or unavailable.
"""

import zipfile
from pathlib import Path

import requests
from datasets import load_dataset
from huggingface_hub import HfApi

ROOT = Path(__file__).resolve().parent.parent
EXT_DIR = ROOT / "data" / "external"


def main():
    api = HfApi()
    hf_repos = [
        ("vineesh_se", "Vineeshsuiii/Software_Engineering_interview_datasets"),
        ("ali_alkhars", "ali-alkhars/interviews"),
        ("shimogerald_coach", "shimogerald/interview-coach-dataset"),
        ("juasdexter_iq", "juasdexter/interview_questions"),
    ]

    for slug, repo in hf_repos:
        out = EXT_DIR / slug
        out.mkdir(parents=True, exist_ok=True)
        try:
            info = api.dataset_info(repo)
            card = getattr(info, "cardData", None) or {}
            lic = card.get("license") if isinstance(card, dict) else getattr(card, "license", None)
            print(f"=== {repo} === license={lic} | sha={getattr(info, 'sha', '')[:10]}")
            ds = load_dataset(repo)
            for split_name, split_ds in ds.items():
                df = split_ds.to_pandas()
                df.to_csv(out / f"{split_name}.csv", index=False)
                print(f"  saved {split_name}.csv: shape={df.shape}, cols={list(df.columns)}")
        except Exception as e:
            print(f"=== {repo} ERROR === {type(e).__name__}: {e}")

    k_url = "https://www.kaggle.com/api/v1/datasets/download/syedmharis/software-engineering-interview-questions-dataset"
    try:
        r = requests.get(k_url, timeout=25, allow_redirects=True)
        print(f"=== Kaggle syedmharis === status={r.status_code}, len={len(r.content)}, content_type={r.headers.get('content-type')}")
        if r.status_code == 200 and r.content[:2] == b"PK":
            k_zip = EXT_DIR / "kaggle_syedmharis.zip"
            k_zip.write_bytes(r.content)
            k_dir = EXT_DIR / "kaggle_syedmharis"
            k_dir.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(k_zip) as zf:
                zf.extractall(k_dir)
                print("  extracted:", zf.namelist())
        else:
            print("  Kaggle download did not return a zip (likely requires Kaggle login/API key).")
    except Exception as e:
        print(f"=== Kaggle ERROR === {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
