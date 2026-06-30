from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q
import logging
from .models import Cliente
from .forms import ClienteForm

logger = logging.getLogger('erp_ufg')

class ClienteListView(LoginRequiredMixin, ListView):
    model = Cliente
    template_name = 'clientes/cliente_list.html'
    context_object_name = 'clientes'

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(nome_fantasia__icontains=search) | Q(cnpj_cpf__icontains=search) | Q(razao_social__icontains=search)
            )
        return queryset

class ClienteDetailView(LoginRequiredMixin, DetailView):
    model = Cliente
    template_name = 'clientes/cliente_detail.html'
    context_object_name = 'cliente'

class ClienteCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Cliente
    form_class = ClienteForm
    template_name = 'clientes/cliente_form.html'
    success_url = reverse_lazy('cliente_list')
    success_message = "Cliente cadastrado com sucesso!"

    def form_valid(self, form):
        response = super().form_valid(form)
        logger.info(f"Cliente '{self.object.nome_fantasia}' (CNPJ/CPF: {self.object.cnpj_cpf}) cadastrado com sucesso pelo usuário '{self.request.user.username}'")
        return response

class ClienteUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Cliente
    form_class = ClienteForm
    template_name = 'clientes/cliente_form.html'
    success_url = reverse_lazy('cliente_list')
    success_message = "Cliente atualizado com sucesso!"

    def form_valid(self, form):
        response = super().form_valid(form)
        logger.info(f"Cliente '{self.object.nome_fantasia}' (ID: {self.object.id}) atualizado com sucesso pelo usuário '{self.request.user.username}'")
        return response

class ClienteDeleteView(LoginRequiredMixin, DeleteView):
    model = Cliente
    template_name = 'clientes/cliente_confirm_delete.html'
    success_url = reverse_lazy('cliente_list')
    
    def delete(self, request, *args, **kwargs):
        from django.contrib import messages
        cliente = self.get_object()
        cliente_nome = cliente.nome_fantasia
        cliente_id = cliente.id
        messages.success(self.request, "Cliente removido com sucesso!")
        response = super().delete(request, *args, **kwargs)
        logger.info(f"Cliente '{cliente_nome}' (ID: {cliente_id}) removido pelo usuário '{self.request.user.username}'")
        return response

