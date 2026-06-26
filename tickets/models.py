from django.conf import settings
from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField("Название", max_length=120, unique=True)
    description = models.TextField("Описание", blank=True)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Equipment(models.Model):
    inventory_number = models.CharField("Инвентарный номер", max_length=60, unique=True)
    title = models.CharField("Наименование", max_length=160)
    location = models.CharField("Расположение", max_length=160, blank=True)

    class Meta:
        verbose_name = "Оборудование"
        verbose_name_plural = "Оборудование"
        ordering = ["inventory_number"]

    def __str__(self):
        return f"{self.inventory_number} - {self.title}"


class Ticket(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новая"
        IN_PROGRESS = "in_progress", "В работе"
        WAITING = "waiting", "Ожидает уточнения"
        DONE = "done", "Выполнена"
        CLOSED = "closed", "Закрыта"

    class Priority(models.TextChoices):
        LOW = "low", "Низкий"
        NORMAL = "normal", "Обычный"
        HIGH = "high", "Высокий"
        CRITICAL = "critical", "Критический"

    title = models.CharField("Тема", max_length=180)
    description = models.TextField("Описание проблемы")
    category = models.ForeignKey(Category, verbose_name="Категория", on_delete=models.PROTECT)
    equipment = models.ForeignKey(
        Equipment,
        verbose_name="Оборудование",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    priority = models.CharField("Приоритет", max_length=20, choices=Priority.choices, default=Priority.NORMAL)
    status = models.CharField("Статус", max_length=20, choices=Status.choices, default=Status.NEW)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Автор",
        related_name="created_tickets",
        on_delete=models.CASCADE,
    )
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Исполнитель",
        related_name="assigned_tickets",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField("Создана", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлена", auto_now=True)

    class Meta:
        verbose_name = "Заявка"
        verbose_name_plural = "Заявки"
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.pk} {self.title}"

    def get_absolute_url(self):
        return reverse("ticket_detail", kwargs={"pk": self.pk})

    @property
    def is_active(self):
        return self.status not in {self.Status.DONE, self.Status.CLOSED}


class Comment(models.Model):
    ticket = models.ForeignKey(Ticket, verbose_name="Заявка", related_name="comments", on_delete=models.CASCADE)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="Автор", on_delete=models.CASCADE)
    text = models.TextField("Комментарий")
    created_at = models.DateTimeField("Создан", auto_now_add=True)
    is_internal = models.BooleanField("Служебный комментарий", default=False)

    class Meta:
        verbose_name = "Комментарий"
        verbose_name_plural = "Комментарии"
        ordering = ["created_at"]

    def __str__(self):
        return f"Комментарий к заявке #{self.ticket_id}"
