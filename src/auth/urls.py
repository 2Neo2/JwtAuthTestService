from django.urls import path, include


urlpatterns: list = [
    path('api/', include(('auth.api.urls', 'api'), namespace='api')),
]
