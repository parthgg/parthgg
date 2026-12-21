"""Run the portal on your own computer for testing: no Google setup needed.

  python scripts/run_local.py

- Admin:  http://localhost:8000/admin   (login: admin@local.test / admin)
- Put each test event's photos/videos in a sub-folder of ./my-events,
  e.g. my-events/wedding_sharma_2026, and paste that sub-folder name
  (wedding_sharma_2026) as the "Drive folder link" when creating the event.
"""
import os
import shutil
import sys
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
MODELS = ROOT / "models"
EVENTS = ROOT / "my-events"
FILES = {
    "face_detection_yunet_2023mar.onnx":
        "https://huggingface.co/opencv/face_detection_yunet/resolve/main/face_detection_yunet_2023mar.onnx",
    "face_recognition_sface_2021dec.onnx":
        "https://huggingface.co/opencv/face_recognition_sface/resolve/main/face_recognition_sface_2021dec.onnx",
}


def main() -> None:
    MODELS.mkdir(exist_ok=True)
    for name, url in FILES.items():
        if not (MODELS / name).exists() or (MODELS / name).stat().st_size < 100_000:
            print(f"Downloading face model {name} ...")
            urllib.request.urlretrieve(url, MODELS / name)
    sample = EVENTS / "sample_event_folder"
    sample.mkdir(parents=True, exist_ok=True)
    if not shutil.which("ffmpeg"):
        print("\nNOTE: ffmpeg is not installed, so VIDEOS will be skipped (photos work fine).")
        print("      Windows: winget install ffmpeg   |   Mac: brew install ffmpeg\n")

    from facesearch.auth import hash_password

    os.environ.update({
        "SECRET_KEY": "local-test-only",
        "DEV_GUEST_LOGIN": "1",
        "ADMIN_EMAIL": "admin@local.test",
        "ADMIN_PASSWORD_HASH": hash_password("admin"),
        "DATA_DIR": str(ROOT / "data" / "local"),
        "LOCAL_SOURCE_ROOT": str(EVENTS),
        "MODELS_DIR": str(MODELS),
        "BASE_URL": "http://localhost:8000",
        "STUDIO_NAME": os.environ.get("STUDIO_NAME", "My Studio"),
    })
    print("=" * 64)
    print(" Face Search portal is starting")
    print(" Admin page:  http://localhost:8000/admin")
    print(" Login:       admin@local.test  /  admin")
    print(f" Test photos: put them in {sample}")
    print("              then create an event with folder: sample_event_folder")
    print(" Stop:        press Ctrl+C in this window")
    print("=" * 64)
    try:
        webbrowser.open("http://localhost:8000/admin")
    except Exception:
        pass
    from facesearch.__main__ import main as cli

    sys.exit(cli(["serve", "--host", "127.0.0.1", "--port", "8000"]))


if __name__ == "__main__":
    main()
