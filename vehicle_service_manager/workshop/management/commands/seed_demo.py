from datetime import timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from workshop.models import Customer, Mechanic, ServiceType, Vehicle, Appointment


class Command(BaseCommand):
    help = "Create sample workshop customers, vehicles, mechanics, services and appointments."

    def handle(self, *args, **options):
        service_data = [
            ("General Service", "Routine vehicle inspection and maintenance", "1500.00", "2.0"),
            ("Oil Change", "Engine oil and oil filter replacement", "900.00", "1.0"),
            ("Brake Inspection", "Brake pad, disc and fluid inspection", "700.00", "1.0"),
            ("Engine Diagnostics", "Engine scan and fault diagnosis", "1200.00", "1.5"),
            ("AC Service", "Air conditioning inspection and service", "1800.00", "2.0"),
            ("Wheel Alignment", "Wheel alignment and balancing", "1000.00", "1.0"),
        ]
        services = {}
        for name, description, price, hours in service_data:
            services[name], _ = ServiceType.objects.get_or_create(name=name, defaults={"description": description, "base_price": Decimal(price), "estimated_hours": Decimal(hours)})

        mechanic, _ = Mechanic.objects.get_or_create(full_name="Kiran Reddy", defaults={"phone": "9000000001", "specialization": "General Mechanic"})
        customer, _ = Customer.objects.get_or_create(phone="9000000002", defaults={"full_name": "Sample Customer", "email": "sample@example.com", "address": "Rajahmundry"})
        vehicle, _ = Vehicle.objects.get_or_create(registration_number="AP05DE1234", defaults={"customer": customer, "make": "Hyundai", "model": "i20", "year": 2021, "fuel_type": "PETROL"})
        Appointment.objects.get_or_create(vehicle=vehicle, service_type=services["General Service"], scheduled_at__date=timezone.localdate() + timedelta(days=1), defaults={"scheduled_at": timezone.now() + timedelta(days=1), "assigned_mechanic": mechanic, "complaint": "Routine maintenance demo booking", "status": "BOOKED", "odometer_km": 28000})
        self.stdout.write(self.style.SUCCESS("Demo workshop data created or already exists."))
