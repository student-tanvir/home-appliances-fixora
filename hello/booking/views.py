




# Create your views here.



from django.shortcuts import render, redirect


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")

        if username == "Tanvir" and password == "Tanvir123":
            request.session["logged_in"] = True
            return redirect("home")

        return render(
            request,
            "booking/login.html",
            {"error": "Invalid username or password."}
        )

    return render(request, "booking/login.html")

def home(request):
    if not request.session.get("logged_in"):
        return redirect("login")

    # This must be your original Customer Service Records HTML.
    return render(request, "booking/home.html")


def logout_view(request):
    request.session.flush()
    return redirect("login")
