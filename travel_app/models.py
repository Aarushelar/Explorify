from django.db import models
from django.conf import settings
import uuid

class Destination(models.Model):
    name = models.CharField(max_length=200)
    country = models.CharField(max_length=200)
    cost_index = models.CharField(max_length=50, choices=[('Low', 'Low'), ('Medium', 'Medium'), ('High', 'High')])
    popularity_score = models.IntegerField(default=0)
    image_url = models.URLField(max_length=500, blank=True, null=True)
    
    def __str__(self):
        return f"{self.name}, {self.country}"

class Coupon(models.Model):
    code = models.CharField(max_length=50, unique=True)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.code

class Trip(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='trips')
    collaborators = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='shared_trips', blank=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    start_date = models.DateField()
    end_date = models.DateField()
    cover_photo = models.URLField(max_length=500, blank=True, null=True)
    budget_limit = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_public = models.BooleanField(default=False)
    share_token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    coupon_applied = models.ForeignKey(Coupon, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    def duration(self):
        return (self.end_date - self.start_date).days + 1

    def __str__(self):
        return self.name

class Stop(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='stops')
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

class Activity(models.Model):
    CATEGORY_CHOICES = [
        ('Sightseeing', 'Sightseeing'),
        ('Food', 'Food'),
        ('Adventure', 'Adventure'),
        ('Relaxation', 'Relaxation'),
        ('Other', 'Other')
    ]
    stop = models.ForeignKey(Stop, on_delete=models.CASCADE, related_name='activities')
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='Other')
    cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    duration_hours = models.DecimalField(max_digits=4, decimal_places=1, default=1.0)
    description = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return self.name

class Expense(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='expenses')
    category = models.CharField(max_length=50)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    
class ChecklistItem(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='checklist_items')
    name = models.CharField(max_length=200)
    is_packed = models.BooleanField(default=False)

class Note(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='notes')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
