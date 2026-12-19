from django.urls import path
from . import views
urlpatterns = [
 path("", views.home, name="home"),
 path("services/", views.services, name="services"),
 path("register/", views.register_view, name="register"),
 path("login/", views.login_view, name="login"),
 path("logout/", views.logout_view, name="logout"),
 path("dashboard/", views.dashboard, name="dashboard"),
 path("book/<int:service_id>/", views.create_booking, name="create_booking"),
 path("booking/<int:booking_id>/", views.booking_detail, name="booking_detail"),
 path("staff-dashboard/", views.staff_dashboard, name="staff_dashboard"),
]
