from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import UserProfile


def role_required(*allowed_roles):

    def decorator(view_func):

        @login_required
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):

            profile = UserProfile.objects.filter(
                user=request.user
            ).first()

            if profile is None:
                raise PermissionDenied(
                    "User profile not found."
                )

            if profile.role not in allowed_roles:
                raise PermissionDenied(
                    "You are not authorized for this action."
                )

            actor_ids = {
                "CUSTOMER": profile.customer_id,
                "OFFICER": profile.officer_id,
                "TECHNICIAN": profile.technician_id,
            }

            if (
                actor_ids.get(profile.role) is None
                or sum(
                    value is not None
                    for value in actor_ids.values()
                ) != 1
            ):
                raise PermissionDenied(
                    "Invalid user profile."
                )

            request.profile = profile

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator