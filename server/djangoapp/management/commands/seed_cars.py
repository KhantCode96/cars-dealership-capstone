import json

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from djangoapp.models import CarMake, CarModel


class Command(BaseCommand):
    help = "Load car makes and models from the course inventory."

    @transaction.atomic
    def handle(self, *args, **options):
        makes = {}
        for car in self.inventory():
            if car["make"] not in makes:
                makes[car["make"]], _ = CarMake.objects.get_or_create(name=car["make"])
            CarModel.objects.get_or_create(
                make=makes[car["make"]], name=car["model"], year=car["year"], body_type=car["bodyType"]
            )
        self.stdout.write(f"Loaded {CarMake.objects.count()} makes and {CarModel.objects.count()} models.")

    def inventory(self):
        path = settings.BASE_DIR / "database" / "data" / "car_records.json"
        return json.loads(path.read_text(encoding="utf-8"))["cars"]
