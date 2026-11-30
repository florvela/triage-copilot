import os

from app.adapters.local.event_watch import scan_new_files


def test_scan_detects_new_files(tmp_path):
    a = tmp_path / "a.json"
    a.write_text("{}", encoding="utf-8")
    os.utime(a, (100, 100))
    result = scan_new_files(tmp_path, since=0.0, pattern="*.json")
    assert a in result.new_files
    assert result.cursor == 100


def test_scan_only_returns_files_after_cursor(tmp_path):
    a = tmp_path / "a.json"
    a.write_text("{}", encoding="utf-8")
    os.utime(a, (100, 100))
    b = tmp_path / "b.json"
    b.write_text("{}", encoding="utf-8")
    os.utime(b, (200, 200))
    result = scan_new_files(tmp_path, since=150.0, pattern="*.json")
    assert b in result.new_files
    assert a not in result.new_files
    assert result.cursor == 200


def test_scan_missing_dir_is_empty(tmp_path):
    result = scan_new_files(tmp_path / "missing", since=0.0)
    assert result.new_files == []
