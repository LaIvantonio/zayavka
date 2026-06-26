from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Comment, Ticket


class TicketFlowTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Принтеры")
        self.user = User.objects.create_user(username="ivan", password="pass12345")
        self.staff = User.objects.create_user(username="tech", password="pass12345", is_staff=True)

    def test_user_can_create_ticket(self):
        self.client.login(username="ivan", password="pass12345")
        response = self.client.post(
            reverse("ticket_create"),
            {
                "title": "Не печатает принтер",
                "category": self.category.id,
                "priority": Ticket.Priority.NORMAL,
                "description": "Документы не отправляются на печать.",
            },
        )

        ticket = Ticket.objects.get()
        self.assertRedirects(response, ticket.get_absolute_url())
        self.assertEqual(ticket.author, self.user)
        self.assertEqual(ticket.status, Ticket.Status.NEW)

    def test_staff_can_accept_ticket(self):
        ticket = Ticket.objects.create(
            title="Не работает сеть",
            category=self.category,
            author=self.user,
            description="Нет доступа к интернету.",
        )
        self.client.login(username="tech", password="pass12345")
        self.client.post(ticket.get_absolute_url(), {"action": "accept"})
        ticket.refresh_from_db()

        self.assertEqual(ticket.assignee, self.staff)
        self.assertEqual(ticket.status, Ticket.Status.IN_PROGRESS)

    def test_user_cannot_see_other_user_ticket(self):
        other = User.objects.create_user(username="petr", password="pass12345")
        ticket = Ticket.objects.create(
            title="Чужая заявка",
            category=self.category,
            author=other,
            description="Текст заявки.",
        )
        self.client.login(username="ivan", password="pass12345")
        response = self.client.get(ticket.get_absolute_url())

        self.assertEqual(response.status_code, 404)

    def test_comment_is_added_to_ticket(self):
        ticket = Ticket.objects.create(
            title="Ошибка ПО",
            category=self.category,
            author=self.user,
            description="Не запускается программа.",
        )
        self.client.login(username="ivan", password="pass12345")
        self.client.post(ticket.get_absolute_url(), {"action": "comment", "text": "Добавил скриншот ошибки."})

        self.assertEqual(Comment.objects.filter(ticket=ticket).count(), 1)
