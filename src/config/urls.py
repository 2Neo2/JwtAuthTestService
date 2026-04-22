"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView


admin.site.site_header = 'Jwt Auth Service admin'

urlpatterns: list = [
    path('admin/', admin.site.urls),
    # path('logs/', include('log_viewer.urls')),
    path('auth/', include(('auth.urls', 'auth'), namespace='auth')),
    path('account/', include(('account.urls', 'account'), namespace='account'))
]

urlpatterns += [
    path('schema/', SpectacularAPIView.as_view(), name='global-schema'),
    path('documentation/', SpectacularRedocView.as_view(url_name='global-schema'), name='global-redoc'),
]
