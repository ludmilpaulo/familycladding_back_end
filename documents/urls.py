from django.urls import path
from .views import DocumentListCreate, DocumentDetail, sign_document, send_document

urlpatterns = [
    path('documents/', DocumentListCreate.as_view(), name='document-list'),
    path('documents/<int:pk>/', DocumentDetail.as_view(), name='document-detail'),
    path('documents/<int:pk>/sign/', sign_document, name='document-sign'),
    path('documents/<int:pk>/send/', send_document, name='document-send'),
]
