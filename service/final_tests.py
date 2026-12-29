from datetime import timedelta
from unittest.mock import patch

from django.test import Client
from django.test.utils import (
    override_settings,
    setup_test_environment,
)
from django.contrib.auth import get_user_model
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from service.models import ServiceRequests, Quotations

setup_test_environment()

User = get_user_model()
results = []


def client_for(username):
    client = Client()
    client.force_login(
        User.objects.get(username=username)
    )
    return client


def check(condition, actual):
    print("Actual:", actual)
    if not condition:
        raise AssertionError(actual)


def run_test(test_id, expected, test):
    print("\n" + "=" * 50)
    print("Test ID:", test_id)
    print("Expected:", expected)

    try:
        with transaction.atomic():
            test()
            transaction.set_rollback(True)

        result = "PASS"

    except AssertionError as error:
        print("Failure:", error)
        result = "FAIL"

    except Exception as error:
        print("Error:", error)
        result = "BLOCKED"

    results.append(result)
    print("Result:", result)


def tc01():
    client = client_for("customer1")

    records = ServiceRequests.objects.filter(
        customer_id=1,
        device_name="Baseline Laptop",
        fault_description="Battery failure",
    )

    before = records.count()

    response = client.post(
        reverse("create_request"),
        {
            "device_name": "Baseline Laptop",
            "fault_description": "Battery failure",
        },
    )

    obj = records.order_by("-request_id").first()

    check(
        response.status_code == 302
        and records.count() == before + 1
        and obj.status == "CREATED",
        f"HTTP {response.status_code}, "
        f"status={obj.status if obj else None}",
    )


def tc02():
    client = client_for("technician1")

    obj = ServiceRequests.objects.get(pk=2)
    before = obj.status
    quote = Quotations.objects.get(request_id=2)

    if before != "AWAITING_APPROVAL" or quote.decision != "PENDING":
        raise RuntimeError("Baseline precondition not met")

    response = client.post(
        reverse("start_repair", args=[2])
    )

    obj.refresh_from_db()

    check(
        response.status_code == 404
        and obj.status == before,
        f"HTTP {response.status_code}, status={obj.status}",
    )


def tc03():
    client = client_for("officer1")
    obj = ServiceRequests.objects.get(pk=8)

    if obj.status != "CREATED":
        raise RuntimeError("Request 8 must be CREATED")

    response = client.post(
        reverse("assign_technician", args=[8]),
        {"technician": 1},
    )

    obj.refresh_from_db()

    check(
        response.status_code == 302
        and obj.status == "ASSIGNED"
        and obj.technician_id == 1,
        f"status={obj.status}, technician={obj.technician_id}",
    )


def tc04():
    customer = client_for("customer2")
    technician = client_for("technician1")

    customer.post(
        reverse("decide_quotation", args=[2]),
        {"decision": "ACCEPTED"},
    )

    response = technician.post(
        reverse("start_repair", args=[2])
    )

    obj = ServiceRequests.objects.get(pk=2)

    check(
        response.status_code == 302
        and obj.status == "IN_REPAIR"
        and obj.repair_started_at is not None,
        f"HTTP {response.status_code}, status={obj.status}",
    )


def tc05():
    client = client_for("customer2")

    response = client.post(
        reverse("decide_quotation", args=[2]),
        {"decision": "REJECTED"},
    )

    obj = ServiceRequests.objects.get(pk=2)
    quote = Quotations.objects.get(pk=2)

    check(
        response.status_code == 302
        and obj.status == "CLOSED_REJECTED"
        and quote.decision == "REJECTED",
        f"status={obj.status}, decision={quote.decision}",
    )


def tc06():
    client = client_for("officer1")

    obj = ServiceRequests.objects.get(pk=1)
    before = obj.status

    if before != "IN_REPAIR":
        raise RuntimeError("Request 1 must be IN_REPAIR")

    response = client.post(
        reverse("deliver_device", args=[1])
    )

    obj.refresh_from_db()

    check(
        response.status_code == 404
        and obj.status == before,
        f"HTTP {response.status_code}, status={obj.status}",
    )


def alert_ids(client):
    response = client.get(
        reverse("quotation_alerts")
    )

    if response.status_code != 200:
        raise AssertionError(
            f"Unexpected HTTP {response.status_code}"
        )

    return [
        q.pk for q in response.context["alerts"]
    ]


def boundary_test(hours, expected_visible):
    client = client_for("officer1")
    now = timezone.now().replace(microsecond=0)

    quote = Quotations.objects.get(pk=2)

    if quote.decision != "PENDING":
        raise RuntimeError("Quotation 2 must be PENDING")

    Quotations.objects.filter(pk=2).update(
        created_at=(
            now - timedelta(hours=hours)
        ).strftime("%Y-%m-%d %H:%M:%S")
    )

    with patch(
        "service.views.timezone.now",
        return_value=now,
    ):
        ids = alert_ids(client)

    visible = 2 in ids

    check(
        visible == expected_visible,
        f"Age={hours} hours, alert={visible}",
    )


def decision_alert_test(decision):
    officer = client_for("officer1")
    customer = client_for("customer2")

    before = alert_ids(officer)

    if 2 not in before:
        raise RuntimeError("Initial alert not found")

    customer.post(
        reverse("decide_quotation", args=[2]),
        {"decision": decision},
    )

    after = alert_ids(officer)
    quote = Quotations.objects.get(pk=2)

    check(
        2 not in after and quote.decision == decision,
        f"Before={before}, After={after}, "
        f"Decision={quote.decision}",
    )


def tc12():
    client = client_for("officer1")

    Quotations.objects.filter(
        decision="PENDING"
    ).update(
        created_at=timezone.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    )

    response = client.get(
        reverse("quotation_alerts")
    )

    check(
        response.status_code == 200
        and response.context["alert_count"] == 0
        and b"No overdue quotations found."
        in response.content,
        f"HTTP {response.status_code}, "
        f"count={response.context['alert_count']}",
    )


def tc13():
    client = client_for("customer1")

    response = client.get(
        reverse("quotation_alerts")
    )

    check(
        response.status_code == 403,
        f"HTTP {response.status_code}",
    )


with override_settings(
    ALLOWED_HOSTS=["testserver"]
):
    run_test("TC01", "CREATED", tc01)
    run_test("TC02", "404, status unchanged", tc02)
    run_test("TC03", "ASSIGNED", tc03)
    run_test("TC04", "IN_REPAIR", tc04)
    run_test("TC05", "CLOSED_REJECTED", tc05)
    run_test("TC06", "404, status unchanged", tc06)

    run_test(
        "TC07", "47h: no alert",
        lambda: boundary_test(47, False)
    )

    run_test(
        "TC08", "48h: alert",
        lambda: boundary_test(48, True)
    )

    run_test(
        "TC09", "49h: alert",
        lambda: boundary_test(49, True)
    )

    run_test(
        "TC10", "Accepted alert removed",
        lambda: decision_alert_test("ACCEPTED")
    )

    run_test(
        "TC11", "Rejected alert removed",
        lambda: decision_alert_test("REJECTED")
    )

    run_test("TC12", "Zero alerts", tc12)
    run_test("TC13", "HTTP 403", tc13)


print("\n" + "=" * 50)
print("FINAL TEST SUMMARY")
print("Total:", len(results))
print("PASS:", results.count("PASS"))
print("FAIL:", results.count("FAIL"))
print("BLOCKED:", results.count("BLOCKED"))