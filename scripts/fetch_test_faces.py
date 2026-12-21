"""Fetch a few labelled faces from the public LFW dataset for the real-model tests.

Usage: python scripts/fetch_test_faces.py [out_dir]   (default data/test_faces)
Needs: pip install pyarrow. Downloads ~190 MB once, keeps 8 photos x 5 people.
"""
import collections
import json
import sys
import tempfile
import urllib.request
from pathlib import Path

import pyarrow.parquet as pq

URL = "https://huggingface.co/datasets/logasja/lfw/resolve/main/data/train-00000-of-00001.parquet"
PEOPLE = {"Colin_Powell", "Tony_Blair", "Serena_Williams", "Vladimir_Putin", "Gloria_Macapagal_Arroyo"}

out = Path(sys.argv[1] if len(sys.argv) > 1 else "data/test_faces")
with tempfile.NamedTemporaryFile(suffix=".parquet") as tmp:
    urllib.request.urlretrieve(URL, tmp.name)
    f = pq.ParquetFile(tmp.name)
    names = json.loads(f.schema_arrow.metadata[b"huggingface"])["info"]["features"]["label"]["names"]
    count = collections.Counter()
    for batch in f.iter_batches(columns=["label", "image"]):
        for row in batch.to_pylist():
            name = names[row["label"]]
            if name in PEOPLE and count[name] < 8:
                count[name] += 1
                (out / name).mkdir(parents=True, exist_ok=True)
                (out / name / f"{count[name]}.jpg").write_bytes(row["image"]["bytes"])
print(dict(count))
