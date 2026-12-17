import os

from django.core.management.base import BaseCommand
from django.utils.crypto import get_random_string

from accounts.models import User
from todos.models import Item, TodoList


class Command(BaseCommand):
    help = "Idempotently create a demo account with lists of open and done items."

    def handle(self, *args, **options):
        email = os.environ.get("DEMO_EMAIL", "demo@example.com").strip().lower()
        password = os.environ.get("DEMO_PASSWORD")

        user = User.objects.filter(email=email).first()
        if user is None:
            if not password:
                password = get_random_string(16)
                self.stdout.write(
                    self.style.WARNING(
                        f"Generated password for {email}: {password}"
                    )
                )
            user = User.objects.create_user(email=email, password=password)
            self.stdout.write(self.style.SUCCESS(f"Created demo user {email}"))
        else:
            self.stdout.write(
                f"Demo user {email} already exists; password left unchanged."
            )

        samples = [
            ("Groceries", [("Milk", False), ("Eggs", False), ("Bread", True)]),
            ("Work", [("Send report", True), ("Reply to client", False)]),
        ]
        for name, items in samples:
            todo_list, _ = TodoList.objects.get_or_create(owner=user, name=name)
            for text, done in items:
                Item.objects.get_or_create(
                    todo_list=todo_list, text=text, defaults={"done": done}
                )

        self.stdout.write(self.style.SUCCESS("Demo data is ready."))
