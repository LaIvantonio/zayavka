from django.contrib import admin

from .models import Category, Comment, Equipment, Ticket


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ("inventory_number", "title", "location")
    search_fields = ("inventory_number", "title", "location")


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    readonly_fields = ("created_at",)


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "status", "priority", "category", "author", "assignee", "created_at")
    list_filter = ("status", "priority", "category", "assignee")
    search_fields = ("title", "description", "author__username", "assignee__username")
    readonly_fields = ("created_at", "updated_at")
    autocomplete_fields = ("author", "assignee", "category", "equipment")
    inlines = [CommentInline]


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("ticket", "author", "is_internal", "created_at")
    list_filter = ("is_internal", "created_at")
    search_fields = ("text", "author__username", "ticket__title")
