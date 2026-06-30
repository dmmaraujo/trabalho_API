from django.urls import path
from . import views

urlpatterns = [
    path('', views.ClienteListView.as_view(), name='cliente_list'),
    path('novo/', views.ClienteCreateView.as_view(), name='cliente_create'),
    path('<uuid:pk>/', views.ClienteDetailView.as_view(), name='cliente_detail'),
    path('<uuid:pk>/editar/', views.ClienteUpdateView.as_view(), name='cliente_update'),
    path('<uuid:pk>/excluir/', views.ClienteDeleteView.as_view(), name='cliente_delete'),
]
