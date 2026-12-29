from django import forms

from .models import ServiceRequests


class ServiceRequestForm(forms.ModelForm):

    class Meta:
        model = ServiceRequests

        fields = [
            'device_name',
            'fault_description',
        ]

        widgets = {
            'device_name': forms.TextInput(
                attrs={'class': 'form-control'}
            ),

            'fault_description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4
                }
            ),
        }
from .models import Technicians


class AssignTechnicianForm(forms.Form):

    technician = forms.ModelChoiceField(
        queryset=Technicians.objects.all(),
        empty_label="Select a technician",
        widget=forms.Select(
            attrs={'class': 'form-select'}
        )
    )
class InspectionForm(forms.Form):

    inspection_notes = forms.CharField(
        required=True,
        widget=forms.Textarea(
            attrs={
                'class': 'form-control',
                'rows': 4
            }
        )
    )
from decimal import Decimal


class QuotationForm(forms.Form):

    amount = forms.DecimalField(
        min_value=Decimal('0.01'),
        max_digits=12,
        decimal_places=2,
        widget=forms.NumberInput(
            attrs={
                'class': 'form-control',
                'step': '0.01'
            }
        )
    )

    description = forms.CharField(
        required=True,
        widget=forms.Textarea(
            attrs={
                'class': 'form-control',
                'rows': 4
            }
        )
    )