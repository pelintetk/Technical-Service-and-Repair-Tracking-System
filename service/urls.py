from django.urls import path
from django.contrib.auth import views as auth_views

from . import views


urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='registration/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    path(
        'requests/create/',
        views.create_request,
        name='create_request'
    ),

    path(
        'requests/unassigned/',
        views.unassigned_requests,
        name='unassigned_requests'
    ),

    path(
        'requests/<int:request_id>/assign/',
        views.assign_technician,
        name='assign_technician'
    ),
    path(
        'requests/technician/',
        views.technician_requests,
        name='technician_requests'
    ),

    path(
        'requests/<int:request_id>/inspect/',
        views.inspect_request,
        name='inspect_request'
    ),
    path(
        'requests/<int:request_id>/quotation/',
        views.create_quotation,
        name='create_quotation'
    ),
    path(
        'quotations/customer/',
        views.customer_quotations,
        name='customer_quotations'
    ),

    path(
        'quotations/<int:quotation_id>/decide/',
        views.decide_quotation,
        name='decide_quotation'
    ),
    path(
        'requests/<int:request_id>/start-repair/',
        views.start_repair,
        name='start_repair'
    ),
        path(
        'requests/<int:request_id>/complete/',
        views.complete_repair,
        name='complete_repair'
    ),

    path(
        'requests/repaired/',
        views.repaired_requests,
        name='repaired_requests'
    ),

    path(
        'requests/<int:request_id>/deliver/',
        views.deliver_device,
        name='deliver_device'
    ),
    path(
        'reports/',
        views.reports,
        name='reports'
    ),
    path(
        'alerts/',
        views.quotation_alerts,
        name='quotation_alerts'
    ),
]