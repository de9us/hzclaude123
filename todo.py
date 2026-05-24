"""Простой CLI todo-менеджер.

Хранит задачи в JSON-файле. Поддерживает добавление, просмотр,
завершение, удаление задач и фильтрацию по приоритету/статусу.
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

DEFAULT_STORAGE = Path.home() / ".todo_data.json"
PRIORITIES = ("low", "medium", "high")


def load_tasks(storage: Path) -> list[dict]:
    if not storage.exists():
        return []
    try:
        with storage.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        print(f"Не удалось прочитать {storage}: {e}", file=sys.stderr)
        return []


def save_tasks(storage: Path, tasks: list[dict]) -> None:
    with storage.open("w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)


def next_id(tasks: list[dict]) -> int:
    return max((t["id"] for t in tasks), default=0) + 1


def add_task(tasks: list[dict], title: str, priority: str) -> dict:
    if priority not in PRIORITIES:
        raise ValueError(f"Приоритет должен быть одним из: {', '.join(PRIORITIES)}")
    task = {
        "id": next_id(tasks),
        "title": title,
        "priority": priority,
        "done": False,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    tasks.append(task)
    return task


def find_task(tasks: list[dict], task_id: int) -> dict | None:
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


def format_task(task: dict) -> str:
    mark = "[x]" if task["done"] else "[ ]"
    priority_tag = {"low": "·", "medium": "!", "high": "!!"}[task["priority"]]
    return f"{task['id']:>3} {mark} {priority_tag:<2} {task['title']}"


def cmd_add(args: argparse.Namespace, storage: Path) -> int:
    tasks = load_tasks(storage)
    task = add_task(tasks, args.title, args.priority)
    save_tasks(storage, tasks)
    print(f"Добавлено: {format_task(task)}")
    return 0


def cmd_list(args: argparse.Namespace, storage: Path) -> int:
    tasks = load_tasks(storage)
    if args.priority:
        tasks = [t for t in tasks if t["priority"] == args.priority]
    if args.pending:
        tasks = [t for t in tasks if not t["done"]]
    if args.done:
        tasks = [t for t in tasks if t["done"]]

    if not tasks:
        print("Задач нет.")
        return 0

    priority_order = {"high": 0, "medium": 1, "low": 2}
    tasks.sort(key=lambda t: (t["done"], priority_order[t["priority"]], t["id"]))
    for task in tasks:
        print(format_task(task))
    return 0


def cmd_done(args: argparse.Namespace, storage: Path) -> int:
    tasks = load_tasks(storage)
    task = find_task(tasks, args.id)
    if task is None:
        print(f"Задача #{args.id} не найдена.", file=sys.stderr)
        return 1
    task["done"] = True
    save_tasks(storage, tasks)
    print(f"Выполнено: {format_task(task)}")
    return 0


def cmd_remove(args: argparse.Namespace, storage: Path) -> int:
    tasks = load_tasks(storage)
    task = find_task(tasks, args.id)
    if task is None:
        print(f"Задача #{args.id} не найдена.", file=sys.stderr)
        return 1
    tasks.remove(task)
    save_tasks(storage, tasks)
    print(f"Удалено: #{args.id} {task['title']}")
    return 0


def cmd_clear(args: argparse.Namespace, storage: Path) -> int:
    tasks = load_tasks(storage)
    remaining = [t for t in tasks if not t["done"]]
    removed = len(tasks) - len(remaining)
    save_tasks(storage, remaining)
    print(f"Удалено выполненных задач: {removed}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="todo",
        description="Простой менеджер задач в командной строке.",
    )
    parser.add_argument(
        "--storage",
        type=Path,
        default=DEFAULT_STORAGE,
        help=f"Путь к файлу с задачами (по умолчанию: {DEFAULT_STORAGE})",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Добавить задачу")
    p_add.add_argument("title", help="Текст задачи")
    p_add.add_argument(
        "-p", "--priority",
        choices=PRIORITIES,
        default="medium",
        help="Приоритет задачи",
    )
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="Показать задачи")
    p_list.add_argument("-p", "--priority", choices=PRIORITIES, help="Фильтр по приоритету")
    group = p_list.add_mutually_exclusive_group()
    group.add_argument("--pending", action="store_true", help="Только невыполненные")
    group.add_argument("--done", action="store_true", help="Только выполненные")
    p_list.set_defaults(func=cmd_list)

    p_done = sub.add_parser("done", help="Отметить задачу как выполненную")
    p_done.add_argument("id", type=int, help="ID задачи")
    p_done.set_defaults(func=cmd_done)

    p_remove = sub.add_parser("remove", help="Удалить задачу")
    p_remove.add_argument("id", type=int, help="ID задачи")
    p_remove.set_defaults(func=cmd_remove)

    p_clear = sub.add_parser("clear", help="Удалить все выполненные задачи")
    p_clear.set_defaults(func=cmd_clear)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args, args.storage)


if __name__ == "__main__":
    sys.exit(main())
