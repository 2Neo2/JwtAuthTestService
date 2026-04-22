from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from account.permisson import HasResourcePermission

MOCK_PRODUCTS = [
    {'id': 1, 'name': 'Product A', 'owner_id': 1},
    {'id': 2, 'name': 'Product B', 'owner_id': 2},
    {'id': 3, 'name': 'Product C', 'owner_id': 1},
]
MOCK_ORDERS = [
    {'id': 1, 'title': 'Order 1', 'owner_id': 1},
    {'id': 2, 'title': 'Order 2', 'owner_id': 2},
]

def get_owner_id(request, obj_id, mock_data):
    for item in mock_data:
        if item['id'] == obj_id:
            return item.get('owner_id')
    return None


class MockProductListCreate(APIView):
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated(), HasResourcePermission('products', 'create')]
        return [IsAuthenticated(), HasResourcePermission('products', 'list')]

    def get(self, request):
        try:
            from account.models import AccessRolesRules, BusinessElement
            element = BusinessElement.objects.get(code='products')
            rule = AccessRolesRules.objects.get(role=request.user.role, element=element)
        except:
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)

        if rule.read_all_permission:
            data = MOCK_PRODUCTS
        elif rule.read_permission:
            data = [p for p in MOCK_PRODUCTS if p.get('owner_id') == request.user.id]
        else:
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        return Response(data)

    def post(self, request):
        new_id = max([p['id'] for p in MOCK_PRODUCTS], default=0) + 1
        new_product = {
            'id': new_id,
            'name': request.data.get('name', 'New Product'),
            'owner_id': request.user.id
        }
        MOCK_PRODUCTS.append(new_product)
        return Response(new_product, status=status.HTTP_201_CREATED)

class MockProductDetail(APIView):
    permission_classes = [IsAuthenticated]

    def _get_product(self, pk):
        for p in MOCK_PRODUCTS:
            if p['id'] == pk:
                return p
        return None

    def _check_object_permission(self, request, product, action):
        permission = HasResourcePermission('products', action)
        class MockObj:
            pass
        obj = MockObj()
        obj.owner_id = product.get('owner_id')
        obj.id = product['id']
        return permission.has_object_permission(request, None, obj)

    def get(self, request, pk):
        product = self._get_product(pk)
        if not product:
            return Response(status=status.HTTP_404_NOT_FOUND)
        if not self._check_object_permission(request, product, 'read'):
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        return Response(product)

    def put(self, request, pk):
        product = self._get_product(pk)
        if not product:
            return Response(status=status.HTTP_404_NOT_FOUND)
        if not self._check_object_permission(request, product, 'update'):
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        product['name'] = request.data.get('name', product['name'])
        return Response(product)

    def delete(self, request, pk):
        product = self._get_product(pk)
        if not product:
            return Response(status=status.HTTP_404_NOT_FOUND)
        if not self._check_object_permission(request, product, 'delete'):
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        MOCK_PRODUCTS.remove(product)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MockOrderListCreate(APIView):
    pass


class MockOrderDetail(APIView):
    pass