from django.contrib import admin
from .models import Elevator, FaultRecord, MaintenanceRecord


@admin.register(Elevator)
class ElevatorAdmin(admin.ModelAdmin):
    list_display = ('registration_no', 'building_name', 'created_at')
    search_fields = ('registration_no', 'building_name')
    ordering = ('registration_no',)


@admin.register(FaultRecord)
class FaultRecordAdmin(admin.ModelAdmin):
    list_display = ('elevator', 'description_short', 'reported_at', 'is_resolved', 'resolved_by')
    list_filter = ('is_resolved', 'reported_at')
    search_fields = ('description', 'solution', 'elevator__registration_no')
    ordering = ('-reported_at',)
    actions = ['delete_selected']   # 👈 toplu silme aksiyonu

    def description_short(self, obj):
        return obj.description[:50]
    description_short.short_description = 'Arıza Tanımı'


@admin.register(MaintenanceRecord)
class MaintenanceRecordAdmin(admin.ModelAdmin):
    list_display = ('elevator', 'date', 'technician', 'notes_short')
    list_filter = ('date',)
    search_fields = ('notes', 'elevator__registration_no')
    ordering = ('-date',)
    actions = ['delete_selected']   # 👈 toplu silme aksiyonu

    def notes_short(self, obj):
        return obj.notes[:50]
    notes_short.short_description = 'Notlar'