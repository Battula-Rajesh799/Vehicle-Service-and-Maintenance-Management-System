from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import AppointmentForm, CustomerForm, InvoiceForm, VehicleForm
from .models import Appointment, Customer, Invoice, Mechanic, ServiceType, Vehicle


@login_required
def dashboard(request):
    today = timezone.localdate()
    context = {
        "customer_count": Customer.objects.count(),
        "vehicle_count": Vehicle.objects.count(),
        "appointment_count": Appointment.objects.count(),
        "open_jobs": Appointment.objects.filter(status__in=["BOOKED", "CONFIRMED", "IN_PROGRESS"]).count(),
        "today_appointments": Appointment.objects.filter(scheduled_at__date=today).select_related("vehicle", "vehicle__customer", "service_type", "assigned_mechanic"),
        "recent_invoices": Invoice.objects.select_related("appointment", "appointment__vehicle", "appointment__vehicle__customer")[:5],
        "revenue": sum((invoice.total_amount for invoice in Invoice.objects.filter(payment_status="PAID").select_related("appointment")), start=0),
    }
    return render(request, "workshop/dashboard.html", context)


@login_required
def customer_list(request):
    query = request.GET.get("q", "").strip()
    customers = Customer.objects.all()
    if query:
        customers = customers.filter(Q(full_name__icontains=query) | Q(phone__icontains=query) | Q(email__icontains=query))
    return render(request, "workshop/customer_list.html", {"customers": customers, "query": query})


@login_required
def customer_form(request, pk=None):
    instance = get_object_or_404(Customer, pk=pk) if pk else None
    form = CustomerForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Customer details saved successfully.")
        return redirect("customer_list")
    return render(request, "workshop/form.html", {"form": form, "title": "Edit customer" if instance else "Add customer", "cancel_url": "customer_list"})


@login_required
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == "POST":
        try:
            customer.delete()
            messages.success(request, "Customer deleted.")
        except Exception:
            messages.error(request, "This customer has linked vehicles or service records and cannot be deleted.")
        return redirect("customer_list")
    return render(request, "workshop/confirm_delete.html", {"object": customer, "cancel_url": "customer_list"})


@login_required
def vehicle_list(request):
    query = request.GET.get("q", "").strip()
    vehicles = Vehicle.objects.select_related("customer")
    if query:
        vehicles = vehicles.filter(Q(registration_number__icontains=query) | Q(make__icontains=query) | Q(model__icontains=query) | Q(customer__full_name__icontains=query))
    return render(request, "workshop/vehicle_list.html", {"vehicles": vehicles, "query": query})


@login_required
def vehicle_form(request, pk=None):
    instance = get_object_or_404(Vehicle, pk=pk) if pk else None
    form = VehicleForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Vehicle details saved successfully.")
        return redirect("vehicle_list")
    return render(request, "workshop/form.html", {"form": form, "title": "Edit vehicle" if instance else "Add vehicle", "cancel_url": "vehicle_list"})


@login_required
def vehicle_history(request, pk):
    vehicle = get_object_or_404(Vehicle.objects.select_related("customer"), pk=pk)
    appointments = vehicle.appointments.select_related("service_type", "assigned_mechanic").prefetch_related("invoice")
    return render(request, "workshop/vehicle_history.html", {"vehicle": vehicle, "appointments": appointments})


@login_required
def vehicle_delete(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if request.method == "POST":
        try:
            vehicle.delete()
            messages.success(request, "Vehicle deleted.")
        except Exception:
            messages.error(request, "This vehicle has service appointments and cannot be deleted.")
        return redirect("vehicle_list")
    return render(request, "workshop/confirm_delete.html", {"object": vehicle, "cancel_url": "vehicle_list"})


@login_required
def appointment_list(request):
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    appointments = Appointment.objects.select_related("vehicle", "vehicle__customer", "service_type", "assigned_mechanic")
    if query:
        appointments = appointments.filter(Q(vehicle__registration_number__icontains=query) | Q(vehicle__customer__full_name__icontains=query) | Q(service_type__name__icontains=query))
    if status:
        appointments = appointments.filter(status=status)
    return render(request, "workshop/appointment_list.html", {"appointments": appointments, "query": query, "selected_status": status, "statuses": Appointment.STATUS_CHOICES})


@login_required
def appointment_form(request, pk=None):
    instance = get_object_or_404(Appointment, pk=pk) if pk else None
    form = AppointmentForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Service appointment saved successfully.")
        return redirect("appointment_list")
    return render(request, "workshop/form.html", {"form": form, "title": "Edit appointment" if instance else "Book service", "cancel_url": "appointment_list"})


@login_required
def appointment_delete(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == "POST":
        try:
            appointment.delete()
            messages.success(request, "Appointment deleted.")
        except Exception:
            messages.error(request, "An appointment with an invoice cannot be deleted. Please retain it for audit history.")
        return redirect("appointment_list")
    return render(request, "workshop/confirm_delete.html", {"object": appointment, "cancel_url": "appointment_list"})


@login_required
def invoice_list(request):
    query = request.GET.get("q", "").strip()
    invoices = Invoice.objects.select_related("appointment", "appointment__vehicle", "appointment__vehicle__customer", "appointment__service_type")
    if query:
        invoices = invoices.filter(Q(invoice_number__icontains=query) | Q(appointment__vehicle__registration_number__icontains=query) | Q(appointment__vehicle__customer__full_name__icontains=query))
    return render(request, "workshop/invoice_list.html", {"invoices": invoices, "query": query})


@login_required
def invoice_form(request, pk=None):
    instance = get_object_or_404(Invoice, pk=pk) if pk else None
    form = InvoiceForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        invoice = form.save()
        messages.success(request, f"Invoice {invoice.invoice_number} saved successfully.")
        return redirect("invoice_detail", pk=invoice.pk)
    return render(request, "workshop/form.html", {"form": form, "title": "Edit invoice" if instance else "Create invoice", "cancel_url": "invoice_list"})


@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice.objects.select_related("appointment", "appointment__vehicle", "appointment__vehicle__customer", "appointment__service_type", "appointment__assigned_mechanic"), pk=pk)
    return render(request, "workshop/invoice_detail.html", {"invoice": invoice})
