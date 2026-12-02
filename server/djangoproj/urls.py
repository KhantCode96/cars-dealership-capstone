from django.contrib import admin
from django.urls import include, path, re_path
from django.views.generic import TemplateView

from djangoapp import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("djangoapp/", include("djangoapp.urls")),
    path("about/", TemplateView.as_view(template_name="About.html")),
    path("contact/", TemplateView.as_view(template_name="Contact.html")),
    path("fetchDealers", views.dealers),
    path("fetchDealers/<str:state>", views.dealers),
    path("fetchDealer/<int:dealer_id>", views.dealer),
    path("fetchReviews/dealer/<int:dealer_id>", views.reviews),
    path("analyze/<path:text>", views.analyze),
    re_path(r"^(?:dealers(?:/[^/]+)?|dealer/[0-9]+(?:/review)?|login|register)?/?$", TemplateView.as_view(template_name="index.html")),
]
