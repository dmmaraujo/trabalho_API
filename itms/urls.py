from django.urls import path
from . import views

app_name = 'itms'

urlpatterns = [
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    path('tickets/', views.TicketListView.as_view(), name='ticket_list'),
    path('tickets/chat/', views.ChatTicketsView.as_view(), name='ticket_chat'),
    path('tickets/new/', views.TicketCreateView.as_view(), name='ticket_create'),
    path('tickets/<uuid:pk>/edit/', views.TicketUpdateView.as_view(), name='ticket_edit'),
    path('tickets/<uuid:pk>/delete/', views.TicketDeleteView.as_view(), name='ticket_delete'),
    
    # Mudanças
    path('mudancas/', views.ChangeListView.as_view(), name='change_list'),
    path('mudancas/new/', views.ChangeCreateView.as_view(), name='change_create'),
    path('mudancas/<uuid:pk>/edit/', views.ChangeUpdateView.as_view(), name='change_edit'),
    path('mudancas/<uuid:pk>/delete/', views.ChangeDeleteView.as_view(), name='change_delete'),
]
