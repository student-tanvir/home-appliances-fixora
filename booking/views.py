from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from .forms import BookingForm, RegisterForm
from .models import Booking, EngineerProfile, Service

def home(request):
    return render(request, "booking/home.html", {"services": Service.objects.filter(is_active=True)[:6]})

def services(request):
    return render(request, "booking/services.html", {"services": Service.objects.filter(is_active=True)})

def register_view(request):
    if request.user.is_authenticated: return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Account created successfully.")
        return redirect("dashboard")
    return render(request, "booking/register.html", {"form":form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect("staff_dashboard" if request.user.is_staff else "dashboard")
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        return redirect("staff_dashboard" if user.is_staff else "dashboard")
    return render(request, "booking/login.html", {"form":form})

def logout_view(request):
    if request.method == "POST": logout(request)
    return redirect("home")

@login_required
def dashboard(request):
    if request.user.is_staff: return redirect("staff_dashboard")
    bookings = Booking.objects.filter(customer=request.user).select_related("service","engineer__user")
    return render(request, "booking/dashboard.html", {"bookings":bookings})

@login_required
def create_booking(request, service_id):
    service = get_object_or_404(Service, pk=service_id, is_active=True)
    form = BookingForm(request.POST or None, initial={"customer_name":request.user.get_full_name() or request.user.username})
    if request.method == "POST" and form.is_valid():
        booking = form.save(commit=False)
        booking.customer = request.user
        booking.service = service
        booking.quoted_price = service.price
        booking.save()
        messages.success(request, "Your service request has been submitted.")
        return redirect("booking_detail", booking_id=booking.pk)
    return render(request, "booking/booking_form.html", {"form":form,"service":service})

@login_required
def booking_detail(request, booking_id):
    booking = get_object_or_404(Booking.objects.select_related("service","engineer__user","customer"), pk=booking_id)
    if not request.user.is_staff and booking.customer_id != request.user.id:
        messages.error(request, "You cannot view that booking.")
        return redirect("dashboard")
    return render(request, "booking/booking_detail.html", {"booking":booking})

def staff_required(user):
    return user.is_authenticated and user.is_staff

@login_required
@user_passes_test(staff_required, login_url="login")
def staff_dashboard(request):
    if request.method == "POST":
        if request.POST.get("action") == "add_engineer":
            username=request.POST.get("username","").strip()
            name=request.POST.get("first_name","").strip()
            password=request.POST.get("password","")
            if not username or not name or len(password)<8:
                messages.error(request,"Enter a name, username and password of at least 8 characters.")
            elif User.objects.filter(username=username).exists():
                messages.error(request,"That username already exists.")
            else:
                user=User.objects.create_user(username=username,password=password,first_name=name,email=request.POST.get("email","").strip())
                EngineerProfile.objects.create(user=user,phone=request.POST.get("phone","").strip(),skills=request.POST.get("skills","").strip())
                messages.success(request,f"Engineer {name} added.")
            return redirect("staff_dashboard")
        booking=get_object_or_404(Booking,pk=request.POST.get("booking_id"))
        eid=request.POST.get("engineer","")
        booking.engineer=get_object_or_404(EngineerProfile,pk=eid) if eid else None
        status=request.POST.get("status","")
        if status in dict(Booking.Status.choices): booking.status=status
        elif booking.engineer and booking.status == Booking.Status.PENDING: booking.status=Booking.Status.ASSIGNED
        booking.save()
        messages.success(request,f"Booking #{booking.pk} updated.")
        return redirect("staff_dashboard")
    bookings=Booking.objects.select_related("customer","service","engineer__user")
    return render(request,"booking/staff_dashboard.html",{
        "bookings":bookings,"engineers":EngineerProfile.objects.select_related("user"),
        "total_bookings":bookings.count(),
        "pending_bookings":bookings.filter(status="pending").count(),
        "active_bookings":bookings.filter(status__in=["confirmed","assigned","in_progress"]).count(),
        "completed_bookings":bookings.filter(status="completed").count(),
        "statuses":Booking.Status.choices,
    })
