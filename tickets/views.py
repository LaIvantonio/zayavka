from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.http import HttpResponseForbidden, Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CommentForm, RegisterForm, StaffTicketForm, TicketForm
from .models import Category, Ticket


def home(request):
    stats = Ticket.objects.aggregate(
        total=Count("id"),
        active=Count("id", filter=~Q(status__in=[Ticket.Status.DONE, Ticket.Status.CLOSED])),
        closed=Count("id", filter=Q(status=Ticket.Status.CLOSED)),
    )
    return render(request, "tickets/home.html", {"stats": stats})


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Регистрация выполнена. Теперь можно создать первую заявку.")
            return redirect("ticket_list")
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})


def _visible_tickets_for(user):
    queryset = Ticket.objects.select_related("category", "equipment", "author", "assignee")
    if user.is_staff:
        return queryset
    return queryset.filter(author=user)


@login_required
def ticket_list(request):
    tickets = _visible_tickets_for(request.user)

    status = request.GET.get("status") or ""
    category = request.GET.get("category") or ""
    priority = request.GET.get("priority") or ""
    assignee = request.GET.get("assignee") or ""

    if status:
        tickets = tickets.filter(status=status)
    if category:
        tickets = tickets.filter(category_id=category)
    if priority:
        tickets = tickets.filter(priority=priority)
    if assignee and request.user.is_staff:
        tickets = tickets.filter(assignee_id=assignee)

    context = {
        "tickets": tickets,
        "categories": Category.objects.all(),
        "staff_users": User.objects.filter(is_staff=True).order_by("username"),
        "statuses": Ticket.Status.choices,
        "priorities": Ticket.Priority.choices,
        "filters": {
            "status": status,
            "category": category,
            "priority": priority,
            "assignee": assignee,
        },
    }
    return render(request, "tickets/ticket_list.html", context)


@login_required
def ticket_create(request):
    if request.method == "POST":
        form = TicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.author = request.user
            ticket.save()
            messages.success(request, f"Заявка #{ticket.pk} создана.")
            return redirect(ticket)
    else:
        form = TicketForm()
    return render(request, "tickets/ticket_form.html", {"form": form})


def _get_visible_ticket_or_404(user, pk):
    ticket = get_object_or_404(
        Ticket.objects.select_related("category", "equipment", "author", "assignee").prefetch_related("comments__author"),
        pk=pk,
    )
    if user.is_staff or ticket.author_id == user.id:
        return ticket
    raise Http404


@login_required
def ticket_detail(request, pk):
    ticket = _get_visible_ticket_or_404(request.user, pk)
    staff_form = StaffTicketForm(instance=ticket) if request.user.is_staff else None

    visible_comments = ticket.comments.all()
    if not request.user.is_staff:
        visible_comments = visible_comments.filter(is_internal=False)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "accept":
            if not request.user.is_staff:
                return HttpResponseForbidden("Недостаточно прав")
            ticket.assignee = request.user
            ticket.status = Ticket.Status.IN_PROGRESS
            ticket.save(update_fields=["assignee", "status", "updated_at"])
            messages.success(request, "Заявка принята в работу.")
            return redirect(ticket)

        if action == "update":
            if not request.user.is_staff:
                return HttpResponseForbidden("Недостаточно прав")
            staff_form = StaffTicketForm(request.POST, instance=ticket)
            if staff_form.is_valid():
                staff_form.save()
                messages.success(request, "Параметры заявки обновлены.")
                return redirect(ticket)

        if action == "comment":
            comment_form = CommentForm(request.POST, user=request.user)
            if comment_form.is_valid():
                comment = comment_form.save(commit=False)
                comment.ticket = ticket
                comment.author = request.user
                if not request.user.is_staff:
                    comment.is_internal = False
                comment.save()
                messages.success(request, "Комментарий добавлен.")
                return redirect(ticket)
    else:
        comment_form = CommentForm(user=request.user)

    context = {
        "ticket": ticket,
        "comments": visible_comments,
        "comment_form": comment_form,
        "staff_form": staff_form,
    }
    return render(request, "tickets/ticket_detail.html", context)
