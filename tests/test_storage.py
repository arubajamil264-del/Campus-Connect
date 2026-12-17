
from campusconnect.storage.json_storage import JSONStorage


def test_load_missing_file(tmp_path):
    storage = JSONStorage(tmp_path / "data.json")

    assert storage.load_data() == []


def test_save_and_load_data(tmp_path):
    storage = JSONStorage(tmp_path / "data.json")

    records = [
        {"title": "Python Workshop"},
        {"title": "AI Workshop"}
    ]

    storage.save_data(records)

    assert storage.load_data() == records


def test_add_record(tmp_path):
    storage = JSONStorage(tmp_path / "data.json")

    storage.add_record({"title": "Python Workshop"})
    storage.add_record({"title": "AI Workshop"})

    assert len(storage.load_data()) == 2


def test_load_corrupted_json(tmp_path):
    storage = JSONStorage(tmp_path / "data.json")

    storage.file_path.parent.mkdir(parents=True, exist_ok=True)
    storage.file_path.write_text("invalid JSON")

    assert storage.load_data() == []


def test_load_empty_file(tmp_path):
    storage = JSONStorage(tmp_path / "data.json")

    storage.file_path.parent.mkdir(parents=True, exist_ok=True)
    storage.file_path.write_text("")

    assert storage.load_data() == []
