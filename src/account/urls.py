from django.urls import path, include


urlpatterns: list = [
    path('api/', include(('account.api.urls', 'api'), namespace='api')),
]
