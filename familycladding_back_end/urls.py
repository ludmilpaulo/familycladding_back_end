from django.urls import path, include
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenRefreshView
from clients.views import EmailTokenObtainPairView, google_auth, register

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/token/', EmailTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/register/', register, name='auth_register'),
    path('auth/google/', google_auth, name='auth_google'),
    path('info/', include('information.urls')),
    path('service/', include('services.urls')),
    path('testim/', include('testimony.urls')),
    path('project/', include('projects.urls')),
    path('invoice/', include('invoices.urls')),
    path('workforce/', include('workforce.urls')),
    path('docs/', include('documents.urls')),
    path('clients/', include('clients.urls')),
    path('blog/', include('blog.urls')),
    path('redirects/', include('redirects.urls')),
    path('seo/', include('seo.urls')),
    path("ckeditor5/", include('django_ckeditor_5.urls'), name="ck_editor_5_upload_file"),
]
if settings.DEBUG:
    urlpatterns = urlpatterns + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns = urlpatterns + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)