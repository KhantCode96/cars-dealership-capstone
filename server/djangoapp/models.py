from django.db import models


class CarMake(models.Model):
    name = models.CharField(max_length=80, unique=True)

    def __str__(self):
        return self.name


class CarModel(models.Model):
    make = models.ForeignKey(CarMake, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    body_type = models.CharField(max_length=40)
    year = models.PositiveSmallIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["make", "name", "year", "body_type"], name="unique_car_model")
        ]

    def __str__(self):
        return f"{self.year} {self.make} {self.name}"


class DealerReview(models.Model):
    dealership = models.PositiveIntegerField(db_index=True)
    name = models.CharField(max_length=150)
    review = models.TextField(max_length=4000)
    purchase = models.BooleanField(default=False)
    purchase_date = models.DateField(null=True)
    car_make = models.CharField(max_length=80, blank=True)
    car_model = models.CharField(max_length=100, blank=True)
    car_year = models.PositiveSmallIntegerField(null=True)
