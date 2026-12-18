from decimal import Decimal
from uuid import uuid4

from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone


class Customer(models.Model):
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20, db_index=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["full_name"]

    def __str__(self):
        return f"{self.full_name} ({self.phone})"


class Vehicle(models.Model):
    FUEL_CHOICES = [
        ("PETROL", "Petrol"),
        ("DIESEL", "Diesel"),
        ("ELECTRIC", "Electric"),
        ("HYBRID", "Hybrid"),
        ("CNG", "CNG"),
        ("OTHER", "Other"),
    ]
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="vehicles")
    registration_number = models.CharField(max_length=20, unique=True)
    make = models.CharField(max_length=60)
    model = models.CharField(max_length=60)
    year = models.PositiveSmallIntegerField(validators=[MinValueValidator(1950), MaxValueValidator(2100)])
    fuel_type = models.CharField(max_length=12, choices=FUEL_CHOICES, default="PETROL")
    vin = models.CharField(max_length=40, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["registration_number"]

    def save(self, *args, **kwargs):
        self.registration_number = self.registration_number.upper().strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.registration_number} - {self.make} {self.model}"


class Mechanic(models.Model):
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20, blank=True)
    specialization = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name


class ServiceType(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(Decimal("0.00"))])
    estimated_hours = models.DecimalField(max_digits=5, decimal_places=1, default=Decimal("1.0"), validators=[MinValueValidator(Decimal("0.1"))])
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Appointment(models.Model):
    STATUS_CHOICES = [
        ("BOOKED", "Booked"),
        ("CONFIRMED", "Confirmed"),
        ("IN_PROGRESS", "In progress"),
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled"),
    ]
    vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT, related_name="appointments")
    service_type = models.ForeignKey(ServiceType, on_delete=models.PROTECT, related_name="appointments")
    assigned_mechanic = models.ForeignKey(Mechanic, on_delete=models.SET_NULL, null=True, blank=True, related_name="appointments")
    scheduled_at = models.DateTimeField()
    complaint = models.TextField(blank=True, help_text="Customer's description of the issue or requested work")
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default="BOOKED")
    odometer_km = models.PositiveIntegerField(null=True, blank=True, validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-scheduled_at"]

    def __str__(self):
        return f"{self.vehicle.registration_number} - {self.service_type.name} ({self.scheduled_at:%d %b %Y})"


class Invoice(models.Model):
    PAYMENT_CHOICES = [("UNPAID", "Unpaid"), ("PAID", "Paid"), ("PARTIAL", "Partially paid")]
    appointment = models.OneToOneField(Appointment, on_delete=models.PROTECT, related_name="invoice")
    invoice_number = models.CharField(max_length=30, unique=True, blank=True)
    parts_cost = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(Decimal("0.00"))])
    labor_cost = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(Decimal("0.00"))])
    tax_percent = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("18.00"), validators=[MinValueValidator(Decimal("0.00")), MaxValueValidator(Decimal("100.00"))])
    payment_status = models.CharField(max_length=10, choices=PAYMENT_CHOICES, default="UNPAID")
    notes = models.TextField(blank=True)
    issued_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-issued_at"]

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            self.invoice_number = f"INV-{timezone.now():%Y%m%d}-{uuid4().hex[:6].upper()}"
        super().save(*args, **kwargs)

    @property
    def subtotal(self):
        return self.parts_cost + self.labor_cost

    @property
    def tax_amount(self):
        return (self.subtotal * self.tax_percent / Decimal("100")).quantize(Decimal("0.01"))

    @property
    def total_amount(self):
        return self.subtotal + self.tax_amount

    def __str__(self):
        return self.invoice_number
