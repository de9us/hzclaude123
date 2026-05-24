"""Тесты для todo CLI."""

import json
from pathlib import Path

import pytest

import todo


@pytest.fixture
def storage(tmp_path: Path) -> Path:
    return tmp_path / "tasks.json"


def test_load_returns_empty_when_no_file(storage: Path) -> None:
    assert todo.load_tasks(storage) == []


def test_save_and_load_roundtrip(storage: Path) -> None:
    tasks = [{"id": 1, "title": "тест", "priority": "low", "done": False, "created_at": "x"}]
    todo.save_tasks(storage, tasks)
    assert todo.load_tasks(storage) == tasks


def test_add_assigns_incremental_id(storage: Path) -> None:
    tasks: list[dict] = []
    a = todo.add_task(tasks, "first", "low")
    b = todo.add_task(tasks, "second", "high")
    assert a["id"] == 1
    assert b["id"] == 2
    assert len(tasks) == 2


def test_add_rejects_invalid_priority() -> None:
    with pytest.raises(ValueError):
        todo.add_task([], "x", "urgent")


def test_find_task_returns_none_for_missing() -> None:
    assert todo.find_task([], 42) is None


def test_cli_add_then_list(storage: Path, capsys: pytest.CaptureFixture) -> None:
    args = ["--storage", str(storage), "add", "купить хлеб", "-p", "high"]
    assert todo.main(args) == 0
    todo.main(["--storage", str(storage), "list"])
    out = capsys.readouterr().out
    assert "купить хлеб" in out


def test_cli_done_marks_task(storage: Path) -> None:
    todo.main(["--storage", str(storage), "add", "task"])
    todo.main(["--storage", str(storage), "done", "1"])
    data = json.loads(storage.read_text(encoding="utf-8"))
    assert data[0]["done"] is True


def test_cli_remove_deletes_task(storage: Path) -> None:
    todo.main(["--storage", str(storage), "add", "a"])
    todo.main(["--storage", str(storage), "add", "b"])
    todo.main(["--storage", str(storage), "remove", "1"])
    data = json.loads(storage.read_text(encoding="utf-8"))
    assert len(data) == 1
    assert data[0]["title"] == "b"


def test_cli_clear_removes_done_only(storage: Path) -> None:
    todo.main(["--storage", str(storage), "add", "a"])
    todo.main(["--storage", str(storage), "add", "b"])
    todo.main(["--storage", str(storage), "done", "1"])
    todo.main(["--storage", str(storage), "clear"])
    data = json.loads(storage.read_text(encoding="utf-8"))
    assert len(data) == 1
    assert data[0]["title"] == "b"


def test_cli_done_unknown_id_returns_error(storage: Path) -> None:
    assert todo.main(["--storage", str(storage), "done", "999"]) == 1
