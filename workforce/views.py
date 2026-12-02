from decimal import Decimal
from rest_framework import generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Employee, AttendanceEntry
from .serializers import EmployeeSerializer, AttendanceEntrySerializer


class EmployeeListCreate(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = EmployeeSerializer
    queryset = Employee.objects.all()


class EmployeeDetail(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = EmployeeSerializer
    queryset = Employee.objects.all()


class AttendanceListCreate(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AttendanceEntrySerializer

    def get_queryset(self):
        qs = AttendanceEntry.objects.select_related('employee').all()
        employee = self.request.query_params.get('employee')
        year = self.request.query_params.get('year')
        month = self.request.query_params.get('month')
        date_from = self.request.query_params.get('from')
        date_to = self.request.query_params.get('to')

        if employee:
            qs = qs.filter(employee_id=employee)
        if year:
            qs = qs.filter(date__year=year)
        if month:
            qs = qs.filter(date__month=month)
        if date_from:
            qs = qs.filter(date__gte=date_from)
        if date_to:
            qs = qs.filter(date__lte=date_to)
        return qs

    def list(self, request, *args, **kwargs):
        queryset = list(self.get_queryset())
        week = request.query_params.get('week')
        if week:
            week_num = int(week)
            queryset = [entry for entry in queryset if entry.week_of_year == week_num]

        serializer = self.get_serializer(queryset, many=True)
        total = sum((entry.effective_amount for entry in queryset), Decimal('0.00'))
        return Response({
            'results': serializer.data,
            'total_amount': str(total),
            'count': len(queryset),
        })


class AttendanceDetail(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AttendanceEntrySerializer
    queryset = AttendanceEntry.objects.select_related('employee').all()


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def attendance_summary(request):
    qs = AttendanceEntry.objects.select_related('employee').all()
    employee = request.query_params.get('employee')
    year = request.query_params.get('year')
    month = request.query_params.get('month')
    if employee:
        qs = qs.filter(employee_id=employee)
    if year:
        qs = qs.filter(date__year=year)
    if month:
        qs = qs.filter(date__month=month)

    by_employee = {}
    for entry in qs:
        key = entry.employee_id
        if key not in by_employee:
            by_employee[key] = {
                'employee_id': entry.employee_id,
                'employee_name': entry.employee.name,
                'days_present': 0,
                'days_absent': 0,
                'total_amount': Decimal('0.00'),
            }
        if entry.present:
            by_employee[key]['days_present'] += 1
            by_employee[key]['total_amount'] += entry.effective_amount
        else:
            by_employee[key]['days_absent'] += 1

    rows = list(by_employee.values())
    for row in rows:
        row['total_amount'] = str(row['total_amount'])

    grand = sum((Decimal(r['total_amount']) for r in rows), Decimal('0.00'))
    return Response({
        'employees': rows,
        'grand_total': str(grand),
        'count': len(rows),
    })
