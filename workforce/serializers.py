from rest_framework import serializers
from .models import Employee, AttendanceEntry


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = [
            'id',
            'name',
            'role',
            'phone',
            'email',
            'default_daily_amount',
            'is_active',
            'created_at',
            'updated_at',
        ]


class AttendanceEntrySerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.name', read_only=True)
    weekday = serializers.CharField(read_only=True)
    weekday_number = serializers.IntegerField(read_only=True)
    month = serializers.IntegerField(read_only=True)
    month_name = serializers.CharField(read_only=True)
    year = serializers.IntegerField(read_only=True)
    week_of_year = serializers.IntegerField(read_only=True)
    day = serializers.IntegerField(read_only=True)
    effective_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True,
    )

    class Meta:
        model = AttendanceEntry
        fields = [
            'id',
            'employee',
            'employee_name',
            'date',
            'present',
            'daily_amount',
            'effective_amount',
            'notes',
            'day',
            'weekday',
            'weekday_number',
            'month',
            'month_name',
            'year',
            'week_of_year',
            'created_at',
            'updated_at',
        ]
