import json
from datetime import date
from urllib.error import URLError

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from . import restapis
from .models import CarModel


def payload(request):
    try:
        data = json.loads(request.body or "{}")
    except (ValueError, UnicodeError):
        return {}
    return data if isinstance(data, dict) else {}


@require_GET
@ensure_csrf_cookie
def session_user(request):
    return JsonResponse({"userName": request.user.username if request.user.is_authenticated else ""})


@require_POST
def login_user(request):
    data = payload(request)
    username = data.get("userName")
    password = data.get("password")
    if not isinstance(username, str) or not isinstance(password, str):
        return JsonResponse({"error": "Enter your username and password."}, status=400)
    user = authenticate(request, username=username, password=password)
    if user is None:
        return JsonResponse({"error": "Incorrect username or password."}, status=401)
    login(request, user)
    return JsonResponse({"userName": user.username, "status": "Authenticated"})


@require_POST
def logout_user(request):
    logout(request)
    return JsonResponse({"status": "Logged out"})


@require_POST
def register(request):
    data = payload(request)
    fields = ("userName", "firstName", "lastName", "email", "password")
    if any(not isinstance(data.get(field), str) or not data[field].strip() for field in fields):
        return JsonResponse({"error": "Complete all five fields."}, status=400)
    user = User(username=data["userName"].strip(), first_name=data["firstName"].strip(),
                last_name=data["lastName"].strip(), email=data["email"].strip())
    try:
        validate_email(user.email)
        user.full_clean(exclude=["password"], validate_unique=False)
        validate_password(data["password"], user)
        user.set_password(data["password"])
        user.save(force_insert=True)
    except ValidationError as error:
        return JsonResponse({"error": " ".join(error.messages)}, status=400)
    except IntegrityError:
        return JsonResponse({"error": "That username is already taken."}, status=409)
    login(request, user)
    return JsonResponse({"userName": user.username, "status": "Registered"}, status=201)


@require_GET
def dealers(request, state=None):
    try:
        return JsonResponse({"dealers": restapis.dealers(state)})
    except (URLError, TimeoutError):
        return JsonResponse({"error": "Dealership data is temporarily unavailable."}, status=503)


@require_GET
def dealer(request, dealer_id):
    try:
        result = restapis.dealer(dealer_id)
    except (URLError, TimeoutError):
        return JsonResponse({"error": "Dealership data is temporarily unavailable."}, status=503)
    if result is None:
        return JsonResponse({"error": "Dealership not found."}, status=404)
    return JsonResponse({"dealer": result})


@require_GET
def reviews(request, dealer_id):
    try:
        results = restapis.reviews(dealer_id)
        results = [dict(item, sentiment=restapis.sentiment(item["review"])) for item in results]
    except (URLError, TimeoutError):
        return JsonResponse({"error": "Reviews are temporarily unavailable."}, status=503)
    return JsonResponse({"reviews": results})


@require_POST
def post_review(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sign in to post a review."}, status=401)
    data = payload(request)
    body = data.get("review")
    try:
        dealer_id = int(data.get("dealership", 0))
        car_id = int(data.get("car_id") or 0)
        purchase_date = date.fromisoformat(data["purchase_date"]) if data.get("purchase_date") else None
    except (TypeError, ValueError):
        return JsonResponse({"error": "Check the dealership, car and date."}, status=400)
    purchased = data.get("purchase") is True
    car = CarModel.objects.select_related("make").filter(pk=car_id).first() if car_id else None
    if not isinstance(body, str) or not 1 <= len(body.strip()) <= 4000:
        return JsonResponse({"error": "Enter a review of up to 4,000 characters."}, status=400)
    if purchased and (not car or not purchase_date or purchase_date > date.today()):
        return JsonResponse({"error": "Select the car and enter a valid purchase date."}, status=400)
    try:
        if not restapis.dealer(dealer_id):
            return JsonResponse({"error": "Dealership not found."}, status=404)
        result = restapis.add_review({
            "dealership": dealer_id,
            "name": request.user.get_username(),
            "review": body.strip(),
            "purchase": purchased,
            "purchase_date": purchase_date if purchased else None,
            "car_make": car.make.name if purchased else "",
            "car_model": car.name if purchased else "",
            "car_year": car.year if purchased else None,
        })
    except (URLError, TimeoutError):
        return JsonResponse({"error": "The review service is temporarily unavailable."}, status=503)
    return JsonResponse({"status": "Review added", "id": result["id"]}, status=201)


@require_GET
def cars(request):
    records = CarModel.objects.order_by("make__name", "name", "year").values(
        "id", "name", "year", "body_type", "make__name"
    )
    return JsonResponse({"CarModels": list(records)})


@require_GET
def analyze(request, text):
    try:
        return JsonResponse({"sentiment": restapis.sentiment(text)})
    except (URLError, TimeoutError):
        return JsonResponse({"error": "Sentiment analysis is temporarily unavailable."}, status=503)
