from django.contrib import admin
from django.utils.html import format_html

from .models import FAQ, ContactMessage, Partner, Project, Service, Stat, Testimonial


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_featured', 'order', 'thumb', 'created_at')
    list_filter = ('category', 'is_featured')
    list_editable = ('is_featured', 'order')
    search_fields = ('title', 'description')

    @admin.display(description='Aperçu')
    def thumb(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:42px;border-radius:6px;object-fit:cover;">',
                obj.image.url,
            )
        return '—'


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    search_fields = ('title', 'description')


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('client_name', 'client_role', 'rating', 'is_active', 'created_at')
    list_filter = ('is_active', 'rating')
    list_editable = ('is_active',)
    search_fields = ('client_name', 'content')


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'order')
    list_editable = ('order',)
    search_fields = ('question', 'answer')


@admin.register(Stat)
class StatAdmin(admin.ModelAdmin):
    list_display = ('label', 'value', 'order', 'is_active')
    list_editable = ('value', 'order', 'is_active')


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ('name', 'order', 'is_active', 'thumb')
    list_editable = ('order', 'is_active')
    search_fields = ('name',)

    @admin.display(description='Logo')
    def thumb(self, obj):
        if obj.logo:
            return format_html(
                '<img src="{}" style="height:36px;background:#222;padding:4px;border-radius:6px;">',
                obj.logo.url,
            )
        return '—'


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'service', 'is_read', 'created_at')
    list_filter = ('is_read', 'service', 'created_at')
    list_editable = ('is_read',)
    search_fields = ('name', 'email', 'subject', 'message')
    readonly_fields = ('name', 'email', 'subject', 'service', 'message', 'created_at')
