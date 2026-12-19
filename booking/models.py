from django.conf import settings
from django.db import models

class Service(models.Model):
    name = models.CharField(max_length=120)
    description = models.TextField()
    price = models.DecimalField(max_digits=9, decimal_places=2)
    duration_minutes = models.PositiveIntegerField(default=60)
    icon = models.CharField(max_length=10, default="🛠️")
    is_active = models.BooleanField(default=True)
    def __str__(self): return self.name

class EngineerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="engineer_profile")
    phone = models.CharField(max_length=20, blank=True)
    skills = models.CharField(max_length=250, blank=True)
    is_available = models.BooleanField(default=True)
    def __str__(self): return self.user.get_full_name() or self.user.username

class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING="pending","Pending"
        CONFIRMED="confirmed","Confirmed"
        ASSIGNED="assigned","Engineer assigned"
        IN_PROGRESS="in_progress","In progress"
        COMPLETED="completed","Completed"
        CANCELLED="cancelled","Cancelled"
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="service_bookings")
    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name="bookings")
    customer_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    problem_description = models.TextField()
    scheduled_for = models.DateTimeField()
    engineer = models.ForeignKey(EngineerProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name="bookings")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    quoted_price = models.DecimalField(max_digits=9, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: ordering = ["-created_at"]
    def __str__(self): return f"#{self.pk} - {self.service.name} - {self.customer_name}"
