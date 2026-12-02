from django.urls import path
from . import views

app_name = "djangoapp"

urlpatterns = [
    path("session", views.session_user),
    path("login", views.login_user),
    path("logout", views.logout_user),
    path("register", views.register),
    path("get_dealers", views.dealers),
    path("get_dealers/<str:state>", views.dealers),
    path("dealer/<int:dealer_id>", views.dealer),
    path("review/dealer/<int:dealer_id>", views.reviews),
    path("add_review", views.post_review),
    path("get_cars", views.cars),
]
