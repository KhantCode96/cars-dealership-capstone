from django.contrib import admin
from .models import CarMake, CarModel, DealerReview


class CarModelInline(admin.TabularInline):
    model = CarModel
    extra = 0


@admin.register(CarMake)
class CarMakeAdmin(admin.ModelAdmin):
    search_fields = ["name"]
    inlines = [CarModelInline]


@admin.register(CarModel)
class CarModelAdmin(admin.ModelAdmin):
    list_display = ["name", "make", "year", "body_type"]
    list_filter = ["make", "year"]


admin.site.register(DealerReview)
admin.site.site_header = "Cars Dealership administration"
