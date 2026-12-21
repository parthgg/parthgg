import pytest

from facesearch.sources import LocalFolderSource, parse_folder_id

ID = "1AbC-d_EfGhIjKlMnOpQrStUvWxYz012"


@pytest.mark.parametrize("link", [
    f"https://drive.google.com/drive/folders/{ID}?usp=sharing",
    f"https://drive.google.com/drive/u/0/folders/{ID}",
    f"https://drive.google.com/open?id={ID}",
    f"  {ID}  ",
])
def test_parse_folder_id_variants(link):
    assert parse_folder_id(link) == ID


@pytest.mark.parametrize("bad", ["", "https://example.com/folders/x", "hello world"])
def test_parse_folder_id_rejects(bad):
    with pytest.raises(ValueError):
        parse_folder_id(bad)


def test_local_source_lists_recursively(tmp_path):
    (tmp_path / "day1").mkdir()
    (tmp_path / "a.jpg").write_bytes(b"a")
    (tmp_path / "day1" / "b.mp4").write_bytes(b"bb")
    src = LocalFolderSource(tmp_path)
    files = sorted(src.list_files(), key=lambda f: f.id)
    assert [f.id for f in files] == ["a.jpg", "day1/b.mp4"]
    assert files[1].name == "b.mp4" and files[1].size == 2
    dest = tmp_path / "out.bin"
    src.download("day1/b.mp4", dest)
    assert dest.read_bytes() == b"bb"
    assert b"".join(src.open_stream("a.jpg")) == b"a"


def test_local_source_refuses_path_escape(tmp_path):
    src = LocalFolderSource(tmp_path / "root")
    (tmp_path / "root").mkdir()
    with pytest.raises(ValueError):
        src.download("../secret", tmp_path / "x")


class _FakeFiles:
    def __init__(self, tree):
        self.tree, self.q = tree, None

    def list(self, q, pageToken=None, **kw):
        self.q, self.token = q.split("'")[1], pageToken
        return self

    def execute(self):
        items = self.tree.get(self.q, [])
        if self.token is None and len(items) > 1:  # force a second page
            return {"files": items[:1], "nextPageToken": "p2"}
        return {"files": items[1:] if self.token else items}


def test_drive_source_recurses_pages_and_skips_google_docs():
    from facesearch.sources import GoogleDriveSource

    tree = {
        "root": [
            {"id": "a", "name": "a.jpg", "mimeType": "image/jpeg", "modifiedTime": "t1", "size": "5"},
            {"id": "sub", "name": "Day 2", "mimeType": GoogleDriveSource.FOLDER_MIME, "modifiedTime": "t"},
            {"id": "doc", "name": "Notes", "mimeType": "application/vnd.google-apps.document", "modifiedTime": "t"},
        ],
        "sub": [{"id": "v", "name": "v.mp4", "mimeType": "video/mp4", "modifiedTime": "t2", "size": "9"}],
    }
    src = object.__new__(GoogleDriveSource)
    src.folder_id = "root"
    files = _FakeFiles(tree)
    src.svc = type("S", (), {"files": lambda self: files})()
    got = sorted((f.id, f.size) for f in src.list_files())
    assert got == [("a", 5), ("v", 9)]
