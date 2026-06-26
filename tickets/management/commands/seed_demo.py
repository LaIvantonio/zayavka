from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from tickets.models import Category, Equipment, Ticket


class Command(BaseCommand):
    help = "Создает демонстрационные справочники и пользователей"

    def handle(self, *args, **options):
        categories = [
            ("Компьютеры", "Неисправности системных блоков и ноутбуков"),
            ("Принтеры", "Печать, сканирование и расходные материалы"),
            ("Сеть", "Подключение к локальной сети и интернету"),
            ("ПО", "Установка и настройка программ"),
        ]
        for name, description in categories:
            Category.objects.get_or_create(name=name, defaults={"description": description})

        Equipment.objects.get_or_create(
            inventory_number="PC-101",
            defaults={"title": "Рабочая станция", "location": "Кабинет 204"},
        )
        Equipment.objects.get_or_create(
            inventory_number="PR-014",
            defaults={"title": "Лазерный принтер", "location": "Приемная"},
        )

        user, _ = User.objects.get_or_create(username="ivan", defaults={"first_name": "Иван"})
        user.set_password("practice12345")
        user.save()

        specialist, _ = User.objects.get_or_create(
            username="tech",
            defaults={"first_name": "Специалист", "is_staff": True},
        )
        specialist.is_staff = True
        specialist.set_password("practice12345")
        specialist.save()

        category = Category.objects.get(name="Принтеры")
        Ticket.objects.get_or_create(
            title="Не печатает принтер",
            author=user,
            defaults={
                "category": category,
                "priority": Ticket.Priority.NORMAL,
                "description": "Принтер не выводит документы на печать, индикатор мигает красным.",
            },
        )

        self.stdout.write(self.style.SUCCESS("Демо-данные созданы. Логины: ivan / tech, пароль: practice12345"))
