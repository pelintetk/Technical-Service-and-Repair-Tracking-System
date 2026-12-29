from getpass import getpass

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from django.db import transaction

from service.models import (
    Customers,
    ServiceOfficers,
    Technicians,
    UserProfile,
)


class Command(BaseCommand):
    help = "Creates demo accounts for existing service actors"

    @transaction.atomic
    def handle(self, *args, **options):

        password = getpass("Demo password: ")

        if len(password) < 8:
            raise CommandError(
                "Password must contain at least 8 characters."
            )

        groups = [
            (Customers, "customer", "CUSTOMER"),
            (ServiceOfficers, "officer", "OFFICER"),
            (Technicians, "technician", "TECHNICIAN"),
        ]

        for model, prefix, role in groups:

            for actor in model.objects.all():

                username = f"{prefix}{actor.pk}"

                user, created = User.objects.get_or_create(
                    username=username,
                    defaults={"email": actor.email}
                )

                if created:
                    user.set_password(password)
                    user.save()

                UserProfile.objects.update_or_create(
                    user=user,
                    defaults={
                        "role": role,
                        "customer": actor if role == "CUSTOMER" else None,
                        "officer": actor if role == "OFFICER" else None,
                        "technician": actor if role == "TECHNICIAN" else None,
                    }
                )

                self.stdout.write(
                    self.style.SUCCESS(
                        f"{username} - {role}"
                    )
                )