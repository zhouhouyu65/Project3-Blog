from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    # Built-in auth views: login / logout (and password views if needed).
    path('accounts/', include('django.contrib.auth.urls')),
    path('', include('blogs.urls')),
]
