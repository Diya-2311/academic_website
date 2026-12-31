"""Database models for Class Assignment Help orders and requests."""

from decimal import Decimal

from django.conf import settings
from django.db import models


class AssignmentOrder(models.Model):
    """Represents a student's submitted assignment request or order."""

    SERVICE_CHOICES = [
        ('Essay Writing', 'Essay Writing'),
        ('Research Papers', 'Research Papers'),
        ('Case Studies', 'Case Studies'),
        ('Programming & Lab Work', 'Programming & Lab Work'),
        ('Editing & Proofreading', 'Editing & Proofreading'),
        ('Presentations & Slides', 'Presentations & Slides'),
    ]

    LEVEL_CHOICES = [
        ('High School & Foundation', 'High School & Foundation ($12/page)'),
        ('Undergraduate', 'Undergraduate ($16/page)'),
        ('Graduate & Capstone', 'Graduate & Capstone ($22/page)'),
    ]

    LEVEL_RATES = {
        'High School & Foundation': Decimal('12.00'),
        'Undergraduate': Decimal('16.00'),
        'Graduate & Capstone': Decimal('22.00'),
    }

    STATUS_CHOICES = [
        ('submitted', 'Submitted'),
        ('in_review', 'In Review'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders',
    )
    service_type = models.CharField(
        max_length=60,
        choices=SERVICE_CHOICES,
        default='Essay Writing',
    )
    academic_level = models.CharField(
        max_length=60,
        choices=LEVEL_CHOICES,
        default='Undergraduate',
    )
    title = models.CharField(max_length=200)
    instructions = models.TextField()
    pages = models.PositiveIntegerField(default=1)
    deadline = models.DateField()
    contact_email = models.EmailField(max_length=254)
    attachment = models.FileField(upload_to='orders/', blank=True, null=True)
    estimated_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=Decimal('16.00'),
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='submitted',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.reference_code} — {self.title}'

    @property
    def reference_code(self):
        if self.pk:
            return f'CAH-{self.pk:04d}'
        return 'CAH-NEW'

    def calculate_estimate(self):
        rate = self.LEVEL_RATES.get(self.academic_level, Decimal('16.00'))
        return rate * Decimal(max(int(self.pages or 1), 1))

    def save(self, *args, **kwargs):
        self.estimated_price = self.calculate_estimate()
        super().save(*args, **kwargs)
