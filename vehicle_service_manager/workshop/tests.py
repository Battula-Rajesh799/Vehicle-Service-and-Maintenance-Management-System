from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta

from .models import Appointment, Customer, Invoice, ServiceType, Vehicle


class WorkshopFlowTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="workshopuser", password="StrongPass123!")
        self.customer = Customer.objects.create(full_name="Asha Kumar", phone="9876543210")
        self.vehicle = Vehicle.objects.create(customer=self.customer, registration_number="ap05ab1234", make="Honda", model="City", year=2022)
        self.service = ServiceType.objects.create(name="General Service", base_price=Decimal("1500.00"))

    def test_vehicle_registration_is_normalized(self):
        self.assertEqual(self.vehicle.registration_number, "AP05AB1234")

    def test_invoice_total_calculation(self):
        appointment = Appointment.objects.create(vehicle=self.vehicle, service_type=self.service, scheduled_at=timezone.now() + timedelta(days=1))
        invoice = Invoice.objects.create(appointment=appointment, parts_cost=Decimal("500.00"), labor_cost=Decimal("1000.00"), tax_percent=Decimal("18.00"))
        self.assertEqual(invoice.subtotal, Decimal("1500.00"))
        self.assertEqual(invoice.tax_amount, Decimal("270.00"))
        self.assertEqual(invoice.total_amount, Decimal("1770.00"))
        self.assertTrue(invoice.invoice_number.startswith("INV-"))

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_dashboard_loads_after_login(self):
        self.client.login(username="workshopuser", password="StrongPass123!")
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Workshop overview")
