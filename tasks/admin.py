from django.contrib import admin
from django.utils import timezone
from django.core.exceptions import ValidationError
from .models import Employee, Task

# Inline for Tasks in Employee admin
class TaskInline(admin.TabularInline):
    model = Task
    extra = 1

# Task Admin
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'employee_name', 'status', 'due_date', 'days_left')
    search_fields = ('title',)
    list_filter = ('status',)

    def employee_name(self, obj):
        return obj.employee.name
    employee_name.short_description = 'Assigned Employee'

    def days_left(self, obj):
        today = timezone.now().date()
        delta = obj.due_date - today
        return delta.days if delta.days > 0 else 'Overdue'
    days_left.short_description = 'Days Left'

    def save_model(self, request, obj, form, change):
        # Validation: Prevent >5 pending tasks per employee
        if obj.status == 'Pending':
            pending_count = Task.objects.filter(employee=obj.employee, status='Pending').exclude(pk=obj.pk).count()
            if pending_count >= 5:
                raise ValidationError("Cannot assign more than 5 pending tasks to the same employee.")
        super().save_model(request, obj, form, change)

# Employee Admin with inline tasks
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'department', 'joining_date')
    inlines = [TaskInline]

admin.site.register(Employee, EmployeeAdmin)
admin.site.register(Task, TaskAdmin)