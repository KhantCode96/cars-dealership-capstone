import json
from functools import lru_cache
from django.core.serializers.json import DjangoJSONEncoder
from urllib.parse import quote
from urllib.request import Request, urlopen

from django.conf import settings


@lru_cache
def seed_data(filename):
    path = settings.BASE_DIR / "database" / "data" / f"{filename}.json"
    return json.loads(path.read_text(encoding="utf-8"))[filename]


def service_request(base_url, path, data=None):
    request = Request(
        base_url.rstrip("/") + "/" + path,
        data=json.dumps(data, cls=DjangoJSONEncoder).encode() if data is not None else None,
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=8) as response:
        return json.load(response)


def dealers(state=None):
    if settings.DEALER_SERVICE_URL:
        path = f"fetchDealers/{quote(state, safe='')}" if state else "fetchDealers"
        return service_request(settings.DEALER_SERVICE_URL, path)
    return [d for d in seed_data("dealerships") if not state or d["state"].casefold() == state.casefold()]


def dealer(dealer_id):
    if settings.DEALER_SERVICE_URL:
        return service_request(settings.DEALER_SERVICE_URL, f"fetchDealer/{dealer_id}")
    return next((d for d in seed_data("dealerships") if d["id"] == dealer_id), None)


def reviews(dealer_id):
    if settings.DEALER_SERVICE_URL:
        return service_request(settings.DEALER_SERVICE_URL, f"fetchReviews/dealer/{dealer_id}")
    from .models import DealerReview

    posted = list(DealerReview.objects.filter(dealership=dealer_id).order_by("-pk").values())
    return posted + [review for review in seed_data("reviews") if review["dealership"] == dealer_id]


def add_review(data):
    if settings.DEALER_SERVICE_URL:
        return service_request(settings.DEALER_SERVICE_URL, "insert_review", data)
    from .models import DealerReview

    return {"id": DealerReview.objects.create(**data).pk}


def sentiment(text):
    if settings.SENTIMENT_SERVICE_URL:
        return service_request(settings.SENTIMENT_SERVICE_URL, f"analyze/{quote(text, safe='')}")["sentiment"]
    from .microservices.sentiment_score import classify

    return classify(text)
