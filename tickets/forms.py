from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Comment, Ticket


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(label="Имя", max_length=150, required=False)
    last_name = forms.CharField(label="Фамилия", max_length=150, required=False)
    email = forms.EmailField(label="Email", required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email")


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ("title", "category", "equipment", "priority", "description")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
        }


class StaffTicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ("status", "priority", "assignee")


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("text", "is_internal")
        widgets = {
            "text": forms.Textarea(attrs={"rows": 3, "placeholder": "Добавьте комментарий или результат работ"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if not (user and user.is_staff):
            self.fields.pop("is_internal")
