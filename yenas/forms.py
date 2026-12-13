from django import forms
from .models import Elevator, FaultRecord, MaintenanceRecord


class BootstrapMixin:
    """Tüm alanlara otomatik Bootstrap sınıfı ekler."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            w = field.widget
            if isinstance(w, forms.CheckboxInput):
                w.attrs['class'] = 'form-check-input'
            elif isinstance(w, forms.Select):
                w.attrs['class'] = 'form-select'
            else:
                w.attrs['class'] = 'form-control'


class ElevatorForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Elevator
        fields = ['registration_no', 'building_name', 'address']


class FaultRecordForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = FaultRecord
        fields = ['elevator', 'reported_at', 'description', 'solution', 'resolved_by', 'is_resolved']
        widgets = {
            'reported_at': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'
            ),
            'description': forms.Textarea(attrs={'rows': 4, 'id': 'id_description'}),
            'solution': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['reported_at'].input_formats = ['%Y-%m-%dT%H:%M']


class MaintenanceForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = MaintenanceRecord
        fields = ['elevator', 'date', 'notes', 'technician']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 4}),
        }

