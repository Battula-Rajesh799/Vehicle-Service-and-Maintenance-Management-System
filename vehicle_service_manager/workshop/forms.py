from django import forms
from .models import Appointment, Customer, Invoice, Vehicle

INPUT_CLASS = "form-control"


class StyledModelForm(forms.ModelForm):
    """Apply a consistent CSS class to form controls."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            existing = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = (existing + " " + INPUT_CLASS).strip()


class CustomerForm(StyledModelForm):
    class Meta:
        model = Customer
        fields = ["full_name", "phone", "email", "address"]
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}


class VehicleForm(StyledModelForm):
    class Meta:
        model = Vehicle
        fields = ["customer", "registration_number", "make", "model", "year", "fuel_type", "vin", "notes"]
        widgets = {"notes": forms.Textarea(attrs={"rows": 3})}


class AppointmentForm(StyledModelForm):
    scheduled_at = forms.DateTimeField(
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local"}),
    )

    class Meta:
        model = Appointment
        fields = ["vehicle", "service_type", "assigned_mechanic", "scheduled_at", "odometer_km", "complaint", "status"]
        widgets = {"complaint": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["assigned_mechanic"].required = False
        self.fields["assigned_mechanic"].queryset = self.fields["assigned_mechanic"].queryset.filter(is_active=True)


class InvoiceForm(StyledModelForm):
    class Meta:
        model = Invoice
        fields = ["appointment", "parts_cost", "labor_cost", "tax_percent", "payment_status", "notes"]
        widgets = {"notes": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        used_ids = Invoice.objects.exclude(pk=self.instance.pk).values_list("appointment_id", flat=True)
        self.fields["appointment"].queryset = Appointment.objects.exclude(pk__in=used_ids).select_related("vehicle", "service_type")
