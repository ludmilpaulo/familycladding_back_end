from django.urls import path

from . import views

urlpatterns = [
    path("me/", views.MeView.as_view(), name="client-me"),
    path("projects/", views.MyProjectsView.as_view(), name="client-my-projects"),
    path("inquiries/", views.MyInquiriesView.as_view(), name="client-my-inquiries"),
    path("appointments/", views.MyAppointmentsView.as_view(), name="client-my-appointments"),
    path("invoices/", views.MyInvoicesView.as_view(), name="client-my-invoices"),
    # Admin
    path("admin/users/", views.AdminClientUserList.as_view(), name="admin-client-users"),
    path(
        "admin/projects/",
        views.AdminClientProjectListCreate.as_view(),
        name="admin-client-projects",
    ),
    path(
        "admin/projects/<int:pk>/",
        views.AdminClientProjectDetail.as_view(),
        name="admin-client-project-detail",
    ),
    path(
        "admin/appointments/",
        views.AdminAppointmentListCreate.as_view(),
        name="admin-appointments",
    ),
    path(
        "admin/appointments/<int:pk>/",
        views.AdminAppointmentDetail.as_view(),
        name="admin-appointment-detail",
    ),
    path(
        "admin/inquiries/",
        views.AdminInquiryList.as_view(),
        name="admin-inquiries",
    ),
    path(
        "admin/inquiries/<int:pk>/",
        views.AdminInquiryDetail.as_view(),
        name="admin-inquiry-detail",
    ),
]
