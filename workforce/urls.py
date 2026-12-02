from django.urls import path
from .views import (
    EmployeeListCreate,
    EmployeeDetail,
    AttendanceListCreate,
    AttendanceDetail,
    attendance_summary,
)

urlpatterns = [
    path('employees/', EmployeeListCreate.as_view(), name='employee-list'),
    path('employees/<int:pk>/', EmployeeDetail.as_view(), name='employee-detail'),
    path('attendance/', AttendanceListCreate.as_view(), name='attendance-list'),
    path('attendance/summary/', attendance_summary, name='attendance-summary'),
    path('attendance/<int:pk>/', AttendanceDetail.as_view(), name='attendance-detail'),
]
