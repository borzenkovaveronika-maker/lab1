import argparse
import json
import os
import sys
from datetime import datetime
from typing import List, Dict, Any

DATA_FILE = "tasks.json"


class TaskHub:
    """Клас для керування списком завдань із збереженням у JSON."""

    def __init__(self, filepath: str = DATA_FILE):
        self.filepath = filepath
        self.tasks: List[Dict[str, Any]] = self._load_tasks()

    def _load_tasks(self) -> List[Dict[str, Any]]:
        """Завантажує завдання з JSON-файлу або повертає порожній список."""
        if not os.path.exists(self.filepath):
            return []
        try:
            with open(self.filepath, "r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            print("[Попередження] Файл даних пошкоджено. Створено новий список.", file=sys.stderr)
            return []

    def _save_tasks(self) -> None:
        """Зберігає поточний список завдань у JSON-файл."""
        with open(self.filepath, "w", encoding="utf-8") as file:
            json.dump(self.tasks, file, ensure_ascii=False, indent=4)

    def _get_next_id(self) -> int:
        """Генерує унікальний порядковий номер завдання."""
        if not self.tasks:
            return 1
        return max(task["id"] for task in self.tasks) + 1

    def _find_task(self, task_id: int) -> Dict[str, Any] | None:
        """Шукає завдання за його ID."""
        for task in self.tasks:
            if task["id"] == task_id:
                return task
        return None

    def add(self, title: str, priority: str = "середній") -> None:
        """Додає нове завдання після перевірки коректності."""
        clean_title = title.strip()
        if not clean_title:
            print("[Помилка] Текст завдання не може бути порожнім.")
            sys.exit(1)

        new_task = {
            "id": self._get_next_id(),
            "title": clean_title,
            "priority": priority,
            "done": False,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        self.tasks.append(new_task)
        self._save_tasks()
        print(f"[OK] Завдання #{new_task['id']} додано: «{clean_title}» (пріоритет: {priority})")

    def show(self, filter_status: str = "all") -> None:
        """Виводить список завдань у вигляді форматованої таблиці."""
        if filter_status == "done":
            filtered = [t for t in self.tasks if t["done"]]
        elif filter_status == "pending":
            filtered = [t for t in self.tasks if not t["done"]]
        else:
            filtered = self.tasks

        if not filtered:
            print("Список завдань порожній.")
            return

        print(f"\n{'ID':<4} | {'Статус':<10} | {'Пріоритет':<10} | {'Створено':<16} | Завдання")
        print("-" * 75)
        for task in filtered:
            status = "[✓] Вик." if task["done"] else "[ ] Актив."
            print(
                f"{task['id']:<4} | {status:<10} | {task['priority']:<10} | "
                f"{task['created_at']:<16} | {task['title']}"
            )
        print()

    def edit(self, task_id: int, new_title: str | None = None, new_priority: str | None = None) -> None:
        """Редагує текст або пріоритет існуючого завдання."""
        if task_id <= 0:
            print("[Помилка] Номер завдання має бути додатним числом.")
            sys.exit(1)

        task = self._find_task(task_id)
        if not task:
            print(f"[Помилка] Завдання з номером #{task_id} не знайдено.")
            sys.exit(1)

        if new_title is None and new_priority is None:
            print("[Помилка] Вкажіть новий текст (--title) або новий пріоритет (--priority) для редагування.")
            sys.exit(1)

        if new_title is not None:
            clean_title = new_title.strip()
            if not clean_title:
                print("[Помилка] Новий текст завдання не може бути порожнім.")
                sys.exit(1)
            task["title"] = clean_title

        if new_priority is not None:
            task["priority"] = new_priority

        self._save_tasks()
        print(f"[OK] Завдання #{task_id} оновлено: «{task['title']}» (пріоритет: {task['priority']})")

    def done(self, task_id: int) -> None:
        """Позначає завдання як виконане."""
        if task_id <= 0:
            print("[Помилка] Номер завдання має бути додатним числом.")
            sys.exit(1)

        task = self._find_task(task_id)
        if not task:
            print(f"[Помилка] Завдання з номером #{task_id} не знайдено.")
            sys.exit(1)

        if task["done"]:
            print(f"[Інфо] Завдання #{task_id} вже позначене як виконане.")
            return

        task["done"] = True
        self._save_tasks()
        print(f"[OK] Завдання #{task_id} виконано!")

    def delete(self, task_id: int) -> None:
        """Видаляє завдання зі списку за його ID."""
        if task_id <= 0:
            print("[Помилка] Номер завдання має бути додатним числом.")
            sys.exit(1)

        task = self._find_task(task_id)
        if not task:
            print(f"[Помилка] Завдання з номером #{task_id} не знайдено.")
            sys.exit(1)

        self.tasks.remove(task)
        self._save_tasks()
        print(f"[OK] Завдання #{task_id} («{task['title']}») видалено.")

    def clear(self) -> None:
        """Видаляє всі виконані завдання."""
        initial_count = len(self.tasks)
        self.tasks = [t for t in self.tasks if not t["done"]]
        removed = initial_count - len(self.tasks)
        self._save_tasks()
        print(f"[OK] Очищено виконаних завдань: {removed}.")


def build_parser() -> argparse.ArgumentParser:
    """Налаштовує парсер CLI-команд та аргументів."""
    parser = argparse.ArgumentParser(
        prog="taskhub",
        description="TaskHub CLI — консольний менеджер для керування списком завдань.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True, help="Доступні команди")

    # Команда add
    add_parser = subparsers.add_parser("add", help="Додати нове завдання")
    add_parser.add_argument("title", type=str, help="Текст завдання")
    add_parser.add_argument(
        "-p", "--priority",
        choices=["низький", "середній", "високий"],
        default="середній",
        help="Пріоритет завдання (за замовчуванням: середній)",
    )

    # Команда show
    show_parser = subparsers.add_parser("show", help="Показати список завдань")
    show_parser.add_argument(
        "-s", "--status",
        choices=["all", "done", "pending"],
        default="all",
        help="Фільтр за статусом: all (усі), done (виконані), pending (активні)",
    )

    # Команда edit
    edit_parser = subparsers.add_parser("edit", help="Редагувати існуюче завдання")
    edit_parser.add_argument("id", type=int, help="Номер (ID) завдання")
    edit_parser.add_argument("-t", "--title", type=str, help="Новий текст завдання")
    edit_parser.add_argument(
        "-p", "--priority",
        choices=["низький", "середній", "високий"],
        help="Новий пріоритет завдання",
    )

    # Команда done
    done_parser = subparsers.add_parser("done", help="Позначити завдання як виконане")
    done_parser.add_argument("id", type=int, help="Номер (ID) завдання")

    # Команда delete
    del_parser = subparsers.add_parser("delete", help="Видалити завдання")
    del_parser.add_argument("id", type=int, help="Номер (ID) завдання")

    # Команда clear
    subparsers.add_parser("clear", help="Видалити всі виконані завдання")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    hub = TaskHub()

    if args.command == "add":
        hub.add(title=args.title, priority=args.priority)
    elif args.command == "show":
        hub.show(filter_status=args.status)
    elif args.command == "edit":
        hub.edit(task_id=args.id, new_title=args.title, new_priority=args.priority)
    elif args.command == "done":
        hub.done(task_id=args.id)
    elif args.command == "delete":
        hub.delete(task_id=args.id)
    elif args.command == "clear":
        hub.clear()


if __name__ == "__main__":
    main()