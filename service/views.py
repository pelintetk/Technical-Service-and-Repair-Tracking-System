from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import UserProfile , Technicians
from datetime import timedelta
from django.utils import timezone

@login_required
def dashboard(request):

    profile = UserProfile.objects.filter(
        user=request.user
    ).first()

    if profile is None:
        raise PermissionDenied("User profile not found.")

    return render(
        request,
        'service/dashboard.html',
        {'profile': profile}
    )
from django.shortcuts import redirect
from django.contrib import messages

from .decorators import role_required
from .forms import ServiceRequestForm


@role_required('CUSTOMER')
def create_request(request):

    if request.method == 'POST':

        form = ServiceRequestForm(request.POST)

        if form.is_valid():

            service_request = form.save(commit=False)

            service_request.customer_id = (
                request.profile.customer_id
            )

            service_request.status = 'CREATED'

            service_request.save()

            messages.success(
                request,
                'Service request created successfully.'
            )

            return redirect('dashboard')

    else:
        form = ServiceRequestForm()

    return render(
        request,
        'service/create_request.html',
        {'form': form}
    )
from .forms import InspectionForm


@role_required('TECHNICIAN')
def technician_requests(request):

    requests = ServiceRequests.objects.filter(
        technician_id=request.profile.technician_id
    )

    return render(
        request,
        'service/technician_requests.html',
        {'requests': requests}
    )


@role_required('TECHNICIAN')
def inspect_request(request, request_id):

    service_request = get_object_or_404(
        ServiceRequests,
        pk=request_id,
        technician_id=request.profile.technician_id,
        status='ASSIGNED'
    )

    if request.method == 'POST':

        form = InspectionForm(request.POST)

        if form.is_valid():

            updated = ServiceRequests.objects.filter(
                pk=request_id,
                technician_id=request.profile.technician_id,
                status='ASSIGNED'
            ).update(
                inspection_notes=form.cleaned_data[
                    'inspection_notes'
                ],
                status='INSPECTED'
            )

            if updated == 1:
                messages.success(
                    request,
                    'Inspection completed successfully.'
                )

                return redirect('dashboard')

            form.add_error(
                None,
                'Request is no longer available.'
            )

    else:
        form = InspectionForm()

    return render(
        request,
        'service/inspect_request.html',
        {
            'form': form,
            'service_request': service_request
        }
    )
from django.shortcuts import get_object_or_404
from django.db import IntegrityError

from .models import ServiceRequests
from .forms import AssignTechnicianForm


@role_required('OFFICER')
def unassigned_requests(request):

    requests = ServiceRequests.objects.filter(
        status='CREATED'
    ).select_related('customer')

    return render(
        request,
        'service/unassigned_requests.html',
        {'requests': requests}
    )


@role_required('OFFICER')
def assign_technician(request, request_id):

    service_request = get_object_or_404(
        ServiceRequests,
        pk=request_id,
        status='CREATED'
    )

    if request.method == 'POST':

        form = AssignTechnicianForm(request.POST)

        if form.is_valid():

            try:
                updated = ServiceRequests.objects.filter(
                    pk=request_id,
                    status='CREATED'
                ).update(
                    technician=form.cleaned_data['technician'],
                    officer_id=request.profile.officer_id,
                    status='ASSIGNED'
                )

            except IntegrityError:
                form.add_error(
                    None,
                    'Assignment could not be completed.'
                )

            else:
                if updated == 1:
                    messages.success(
                        request,
                        'Technician assigned successfully.'
                    )

                    return redirect('dashboard')

                form.add_error(
                    None,
                    'Request is no longer available.'
                )

    else:
        form = AssignTechnicianForm()

    return render(
        request,
        'service/assign_technician.html',
        {
            'form': form,
            'service_request': service_request
        }
    )
from .models import Quotations
from .forms import QuotationForm
from django.db import transaction


@role_required('TECHNICIAN')
def create_quotation(request, request_id):

    service_request = get_object_or_404(
        ServiceRequests,
        pk=request_id,
        technician_id=request.profile.technician_id,
        status='INSPECTED'
    )

    if request.method == 'POST':

        form = QuotationForm(request.POST)

        if form.is_valid():

            try:
                with transaction.atomic():

                    Quotations.objects.create(
                        request=service_request,
                        amount=form.cleaned_data['amount'],
                        description=form.cleaned_data['description'],
                        decision='PENDING'
                    )

            except IntegrityError:

                form.add_error(
                    None,
                    'Quotation could not be created.'
                )

            else:

                messages.success(
                    request,
                    'Quotation created successfully.'
                )

                return redirect('dashboard')

    else:
        form = QuotationForm()

    return render(
        request,
        'service/create_quotation.html',
        {
            'form': form,
            'service_request': service_request
        }
    )
from django.utils import timezone


@role_required('CUSTOMER')
def customer_quotations(request):

    quotations = Quotations.objects.filter(
        request__customer_id=request.profile.customer_id
    ).select_related('request')

    return render(
        request,
        'service/customer_quotations.html',
        {'quotations': quotations}
    )


@role_required('CUSTOMER')
def decide_quotation(request, quotation_id):

    quotation = get_object_or_404(
        Quotations,
        pk=quotation_id,
        request__customer_id=request.profile.customer_id,
        decision='PENDING'
    )

    if request.method != 'POST':
        return redirect('customer_quotations')

    decision = request.POST.get('decision')

    if decision not in ['ACCEPTED', 'REJECTED']:

        messages.error(request, 'Invalid decision.')

        return redirect('customer_quotations')

    try:
        with transaction.atomic():

            updated = Quotations.objects.filter(
                pk=quotation_id,
                request__customer_id=request.profile.customer_id,
                decision='PENDING'
            ).update(
                decision=decision,
                decided_at=timezone.now().strftime(
                    '%Y-%m-%d %H:%M:%S'
                )
            )

    except IntegrityError:

        messages.error(
            request,
            'Decision could not be saved.'
        )

    else:

        if updated == 1:
            messages.success(
                request,
                'Quotation decision saved successfully.'
            )
        else:
            messages.error(
                request,
                'Quotation is no longer pending.'
            )

    return redirect('customer_quotations')
@role_required('TECHNICIAN')
def start_repair(request, request_id):

    if request.method != 'POST':
        return redirect('technician_requests')

    service_request = get_object_or_404(
        ServiceRequests,
        pk=request_id,
        technician_id=request.profile.technician_id,
        status='APPROVED'
    )

    if not Quotations.objects.filter(
        request_id=request_id,
        decision='ACCEPTED'
    ).exists():

        messages.error(
            request,
            'Repair requires an accepted quotation.'
        )

        return redirect('dashboard')

    try:
        updated = ServiceRequests.objects.filter(
            pk=service_request.pk,
            technician_id=request.profile.technician_id,
            status='APPROVED'
        ).update(
            status='IN_REPAIR',
            repair_started_at=timezone.now().strftime(
                '%Y-%m-%d %H:%M:%S'
            )
        )

    except IntegrityError:

        messages.error(
            request,
            'Repair could not be started.'
        )

    else:
        if updated == 1:
            messages.success(
                request,
                'Repair started successfully.'
            )
        else:
            messages.error(
                request,
                'Request is no longer available.'
            )

    return redirect('dashboard')
@role_required('TECHNICIAN')
def complete_repair(request, request_id):

    if request.method != 'POST':
        return redirect('technician_requests')

    service_request = get_object_or_404(
        ServiceRequests,
        pk=request_id,
        technician_id=request.profile.technician_id,
        status='IN_REPAIR'
    )

    try:
        updated = ServiceRequests.objects.filter(
            pk=service_request.pk,
            technician_id=request.profile.technician_id,
            status='IN_REPAIR'
        ).update(
            status='REPAIRED',
            repair_completed_at=timezone.now().strftime(
                '%Y-%m-%d %H:%M:%S'
            )
        )

    except IntegrityError:
        messages.error(request, 'Repair could not be completed.')

    else:
        if updated == 1:
            messages.success(request, 'Repair completed successfully.')
        else:
            messages.error(request, 'Request is no longer available.')

    return redirect('dashboard')


@role_required('OFFICER')
def repaired_requests(request):

    requests = ServiceRequests.objects.filter(
        status='REPAIRED'
    )

    return render(
        request,
        'service/repaired_requests.html',
        {'requests': requests}
    )


@role_required('OFFICER')
def deliver_device(request, request_id):

    if request.method != 'POST':
        return redirect('repaired_requests')

    service_request = get_object_or_404(
        ServiceRequests,
        pk=request_id,
        status='REPAIRED'
    )

    try:
        updated = ServiceRequests.objects.filter(
            pk=service_request.pk,
            status='REPAIRED'
        ).update(
            status='DELIVERED',
            delivered_at=timezone.now().strftime(
                '%Y-%m-%d %H:%M:%S'
            )
        )

    except IntegrityError:
        messages.error(request, 'Device could not be delivered.')

    else:
        if updated == 1:
            messages.success(request, 'Device delivered successfully.')
        else:
            messages.error(request, 'Request is no longer available.')

    return redirect('dashboard')
@role_required('OFFICER')
def reports(request):

    technicians = Technicians.objects.all().order_by('full_name')

    selected_technician = request.GET.get('technician_id', '')

    open_requests = ServiceRequests.objects.none()

    if selected_technician.isdecimal():
        open_requests = ServiceRequests.objects.filter(
            technician_id=selected_technician
        ).exclude(
            status__in=['DELIVERED', 'CLOSED_REJECTED']
        ).select_related(
            'customer', 'technician'
        ).order_by('request_id')

    pending_quotations = Quotations.objects.filter(
        decision='PENDING',
        request__status='AWAITING_APPROVAL'
    ).select_related(
        'request', 'request__customer'
    ).order_by('quotation_id')

    return render(
        request,
        'service/reports.html',
        {
            'technicians': technicians,
            'selected_technician': selected_technician,
            'open_requests': open_requests,
            'pending_quotations': pending_quotations
        }
    )
@role_required('OFFICER')
def quotation_alerts(request):

    cutoff = (
        timezone.now() - timedelta(hours=48)
    ).strftime('%Y-%m-%d %H:%M:%S')

    alerts = Quotations.objects.filter(
        decision='PENDING',
        request__status='AWAITING_APPROVAL',
        created_at__lte=cutoff
    ).select_related(
        'request',
        'request__customer'
    ).order_by('created_at')

    return render(
        request,
        'service/quotation_alerts.html',
        {
            'alerts': alerts,
            'alert_count': alerts.count()
        }
    )