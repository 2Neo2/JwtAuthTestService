from django.urls import path
from .views import (
    UpdatePasswordView,
    DeleteAccountView,
    ProfileView,
    LogoutView,
    AdminPermissionListCreate,
    AdminPermissionDetail
)

from .views_mock import (
    MockProductListCreate,
    MockProductDetail,
    MockOrderListCreate,
    MockOrderDetail
)


urlpatterns: list = [
    path('profile/', ProfileView.as_view(), name='user_profile'),
    path('delete/', DeleteAccountView.as_view(), name='user_delete'),
    path('change-password/', UpdatePasswordView.as_view(), name='user_change_password'),
    path('logout/', LogoutView.as_view(), name='user_logout'),

    path('admin/permissions/', AdminPermissionListCreate.as_view(), name='admin-permissions-list'),
    path('admin/permissions/<int:pk>/', AdminPermissionDetail.as_view(), name='admin-permissions-detail'),

    path('mock/products/', MockProductListCreate.as_view(), name='mock-products-list'),
    path('mock/products/<int:pk>/', MockProductDetail.as_view(), name='mock-products-detail'),

    path('mock/orders/', MockOrderListCreate.as_view(), name='mock-orders-list'),
    path('mock/orders/<int:pk>/', MockOrderDetail.as_view(), name='mock-orders-detail'),
]