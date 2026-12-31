"""Admin registration for Class Assignment Help models."""

from django.contrib import admin

from .models import AssignmentOrder


@admin.register(AssignmentOrder)
class AssignmentOrderAdmin(admin.ModelAdmin):
    list_display = (
        'reference_code',
        'title',
        'service_type',
        'academic_level',
        'pages',
        'estimated_price',
        'deadline',
        'status',
        'contact_email',
        'created_at',
    )
    list_filter = ('status', 'service_type', 'academic_level', 'created_at')
    search_fields = ('title', 'contact_email', 'instructions')
    readonly_fields = ('estimated_price', 'created_at')
