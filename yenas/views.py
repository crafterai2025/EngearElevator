# core/views.py
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import HttpResponse
from .models import Elevator, FaultRecord, MaintenanceRecord
from .forms import ElevatorForm, FaultRecordForm, MaintenanceForm
from .ai_engine import get_similar_fault_suggestions
from django.contrib.auth.decorators import login_required
from django.db import models

# ---------- DASHBOARD ----------

def superuser_required(view_func):
    """Sadece süper kullanıcıya izin verir, değilse ana sayfaya yönlendirir."""
    return user_passes_test(
        lambda u: u.is_authenticated and u.is_superuser,
        login_url='/admin/login/'
    )(view_func)


def dashboard(request):
    # Kullanıcı giriş yapmamışsa tanıtım sayfasını göster
    if not request.user.is_authenticated:
        return render(request, 'landing.html')
    
    # Giriş yapmışsa mevcut dashboard'ı göster
    context = {
        'total_elevators': Elevator.objects.count(),
        'open_faults': FaultRecord.objects.filter(is_resolved=False).count(),
        'total_faults': FaultRecord.objects.count(),
        'recent_faults': FaultRecord.objects.select_related('elevator').order_by('-reported_at')[:5],
        'recent_maintenance': MaintenanceRecord.objects.select_related('elevator').order_by('-date')[:5],
    }
    return render(request, 'dashboard.html', context)

# ---------- ELEVATOR ----------
@login_required
def elevator_list(request):
    q = request.GET.get('q', '').strip()
    qs = Elevator.objects.all().order_by('registration_no')
    if q:
        qs = qs.filter(
            models.Q(building_name__icontains=q) |
            models.Q(registration_no__icontains=q) |
            models.Q(address__icontains=q)
        )
    return render(request, 'elevators/list.html', {'elevators': qs, 'q': q})



@login_required
def elevator_detail(request, pk):
    elevator = get_object_or_404(Elevator, pk=pk)
    return render(request, 'elevators/detail.html', {
        'elevator': elevator,
        'faults': elevator.faults.order_by('-reported_at')[:10],
        'maintenances': elevator.maintenances.order_by('-date')[:10],
    })

@login_required
def elevator_create(request):
    form = ElevatorForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Asansör eklendi.')
        return redirect('elevator_list')
    return render(request, 'elevators/form.html', {'form': form, 'title': 'Yeni Asansör'})

@login_required
def elevator_update(request, pk):
    obj = get_object_or_404(Elevator, pk=pk)
    form = ElevatorForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Asansör güncellendi.')
        return redirect('elevator_list')
    return render(request, 'elevators/form.html', {'form': form, 'title': 'Asansörü Düzenle'})
@login_required
@superuser_required
def elevator_delete(request, pk):
    obj = get_object_or_404(Elevator, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Asansör silindi.')
        return redirect('elevator_list')
    return render(request, 'confirm_delete.html', {'obj': obj, 'back_url': 'elevator_list', 'title': 'Asansör'})


# ---------- FAULT ----------
@login_required
def fault_list(request):
    status = request.GET.get('status', '')
    qs = FaultRecord.objects.select_related('elevator').order_by('-reported_at')
    if status == 'open':
        qs = qs.filter(is_resolved=False)
    elif status == 'closed':
        qs = qs.filter(is_resolved=True)
    return render(request, 'faults/list.html', {'faults': qs, 'status': status})

@login_required
def fault_create(request):
    form = FaultRecordForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Arıza kaydı oluşturuldu.')
        return redirect('fault_list')
    return render(request, 'faults/form.html', {'form': form, 'title': 'Yeni Arıza Kaydı'})

@login_required
def fault_update(request, pk):
    obj = get_object_or_404(FaultRecord, pk=pk)
    form = FaultRecordForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Arıza güncellendi.')
        return redirect('fault_list')
    return render(request, 'faults/form.html', {'form': form, 'title': 'Arızayı Düzenle'})

def fault_ai_suggest(request):
    """HTMX endpoint: arıza tanımına göre benzer çözümleri döner."""
    description = request.POST.get('description', '').strip()
    if not description or len(description) < 5:
        return HttpResponse(
            '<div class="alert alert-warning py-2 mb-0">'
            'Öneri için lütfen önce arıza tanımını yazın (en az 5 karakter).</div>'
        )
    suggestions = get_similar_fault_suggestions(description)
    return render(request, 'faults/_ai_suggestions.html', {'suggestions': suggestions})


# ---------- MAINTENANCE ----------
@login_required
def maintenance_list(request):
    qs = MaintenanceRecord.objects.select_related('elevator').order_by('-date')
    return render(request, 'maintenance/list.html', {'records': qs})

@login_required
def maintenance_create(request):
    form = MaintenanceForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Bakım kaydı eklendi.')
        return redirect('maintenance_list')
    return render(request, 'maintenance/form.html', {'form': form, 'title': 'Yeni Bakım'})

@login_required
def maintenance_update(request, pk):
    obj = get_object_or_404(MaintenanceRecord, pk=pk)
    form = MaintenanceForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Bakım güncellendi.')
        return redirect('maintenance_list')
    return render(request, 'maintenance/form.html', {'form': form, 'title': 'Bakımı Düzenle'})


# ---------- ADMIN ---------




@login_required
@superuser_required
def fault_delete(request, pk):
    obj = get_object_or_404(FaultRecord, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Arıza kaydı silindi.')
        return redirect('fault_list')
    return render(request, 'confirm_delete.html', {
        'obj': obj,
        'back_url': 'fault_list',
        'title': 'Arıza Kaydı',
    })

@login_required
@superuser_required
def maintenance_delete(request, pk):
    obj = get_object_or_404(MaintenanceRecord, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Bakım kaydı silindi.')
        return redirect('maintenance_list')
    return render(request, 'confirm_delete.html', {
        'obj': obj,
        'back_url': 'maintenance_list',
        'title': 'Bakım Kaydı',
    })