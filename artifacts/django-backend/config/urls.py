from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    path('admin/', admin.site.urls),
    
    path('', include('apps.music.urls')),
    # Add your app URLs here:
    # path('api/v1/', include('apps.myapp.urls')),

    
]
