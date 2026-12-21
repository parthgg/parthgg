import subprocess
import sys

from facesearch.auth import verify_password


def test_hash_password_cli():
    out = subprocess.run([sys.executable, "-m", "facesearch", "hash-password", "s3cret"],
                         capture_output=True, text=True, check=True).stdout.strip()
    assert verify_password("s3cret", out)
