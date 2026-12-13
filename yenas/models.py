
# core/models.py
from django.db import models
from django.contrib.auth.models import User

class Elevator(models.Model):
    """Asansör temel bilgileri"""
    registration_no = models.CharField("Kayıt No", max_length=50, unique=True)
    building_name = models.CharField("Bina Adı", max_length=200)
    address = models.TextField("Adres", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.registration_no} - {self.building_name}"

class FaultRecord(models.Model):
    """Arıza kaydı ve çözümü (Yapay zeka buradan beslenecek)"""
    elevator = models.ForeignKey(Elevator, on_delete=models.CASCADE, related_name='faults')
    reported_at = models.DateTimeField("Bildirim Tarihi")
    description = models.TextField("Arıza Tanımı")
    solution = models.TextField("Uygulanan Çözüm")
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name="Çözen Teknisyen")
    is_resolved = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.elevator.registration_no} - {self.description[:30]}"

class MaintenanceRecord(models.Model):
    """Periyodik bakım kayıtları"""
    elevator = models.ForeignKey(Elevator, on_delete=models.CASCADE, related_name='maintenances')
    date = models.DateField("Bakım Tarihi")
    notes = models.TextField("Yapılan İşlemler")
    technician = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

