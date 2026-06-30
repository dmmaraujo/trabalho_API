from django.views.generic import ListView, DetailView, CreateView, UpdateView, TemplateView
from django.urls import reverse_lazy
from django.shortcuts import redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
import urllib.request
import urllib.error
import json
import logging
from .models import TicketModel, ChangeModel
from clientes.models import Cliente
from .infrastructure.repositories import DjangoClientRepository, DjangoTicketRepository, DjangoChangeRepository
from .application.services import ITMSService
from .forms import TicketForm
from django.db.models import Q

logger = logging.getLogger('erp_ufg')


# Dependency Injection (Manual for now)
client_repo = DjangoClientRepository()
ticket_repo = DjangoTicketRepository()
change_repo = DjangoChangeRepository()
itms_service = ITMSService(client_repo, ticket_repo, change_repo)

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'itms/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_clients'] = Cliente.objects.filter(status='active').count()
        context['open_tickets'] = TicketModel.objects.exclude(status='concluido').count()
        context['pending_changes'] = ChangeModel.objects.exclude(status='concluido').count()
        return context

class TicketListView(LoginRequiredMixin, ListView):
    model = TicketModel
    template_name = 'itms/ticket_list.html'
    context_object_name = 'tickets'

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(ticket_number__icontains=search) | 
                Q(titulo__icontains=search) | 
                Q(client__nome_fantasia__icontains=search)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from django.utils import timezone
        context['now'] = timezone.now()
        return context

class TicketCreateView(LoginRequiredMixin, CreateView):
    model = TicketModel
    form_class = TicketForm
    template_name = 'itms/ticket_form.html'
    success_url = reverse_lazy('itms:ticket_list')

    def form_valid(self, form):
        # Use service to handle business logic (like ticket number and SLA)
        client_id = form.cleaned_data['client'].id
        data = {
            'solicitante': form.cleaned_data['solicitante'],
            'tipo': form.cleaned_data['tipo'],
            'categoria': form.cleaned_data['categoria'],
            'titulo': form.cleaned_data['titulo'],
            'descricao': form.cleaned_data['descricao'],
            'prioridade': form.cleaned_data['prioridade'],
            'impacto': form.cleaned_data['impacto'],
        }
        ticket = itms_service.open_ticket(client_id, data)
        logger.info(f"Ticket {ticket.ticket_number} criado para o cliente '{form.cleaned_data['client'].nome_fantasia}' pelo usuário '{self.request.user.username}'")
        return redirect(self.success_url)

class TicketUpdateView(LoginRequiredMixin, UpdateView):
    model = TicketModel
    form_class = TicketForm
    template_name = 'itms/ticket_form.html'
    success_url = reverse_lazy('itms:ticket_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        logger.info(f"Ticket {self.object.ticket_number} atualizado pelo usuário '{self.request.user.username}'")
        return response


class TicketDeleteView(LoginRequiredMixin, TemplateView):
    def post(self, request, pk):
        ticket = TicketModel.objects.get(pk=pk)
        ticket.delete()
        return redirect('itms:ticket_list')

# --- Mudanças (Changes) ---

from .forms import ChangeForm

class ChangeListView(LoginRequiredMixin, ListView):
    model = ChangeModel
    template_name = 'itms/change_list.html'
    context_object_name = 'changes'
    ordering = ['-data_planejada']

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(change_number__icontains=search) | 
                Q(titulo__icontains=search) | 
                Q(client__nome_fantasia__icontains=search)
            )
        return queryset

class ChangeCreateView(LoginRequiredMixin, CreateView):
    model = ChangeModel
    form_class = ChangeForm
    template_name = 'itms/change_form.html'
    success_url = reverse_lazy('itms:change_list')

    def form_valid(self, form):
        client_id = form.cleaned_data['client'].id
        data = form.cleaned_data.copy()
        data.pop('client')
        
        # Converte objetos Django para IDs (Domain Entities não conhecem modelos Django)
        if data.get('executor'):
            data['executor_id'] = data.pop('executor').id
        if data.get('ticket_referencia'):
            data['ticket_referencia_id'] = data.pop('ticket_referencia').id
            
        itms_service.create_change(client_id, data)
        return redirect(self.success_url)

class ChangeUpdateView(LoginRequiredMixin, UpdateView):
    model = ChangeModel
    form_class = ChangeForm
    template_name = 'itms/change_form.html'
    success_url = reverse_lazy('itms:change_list')

    def form_valid(self, form):
        # Para simplificar o MVP de CRUD, salvamos diretamente via ModelForm 
        # mas poderíamos usar o repositório/serviço se houvesse lógica complexa.
        return super().form_valid(form)

class ChangeDeleteView(LoginRequiredMixin, TemplateView):
    # Simplificado para deletar e redirecionar
    def post(self, request, pk):
        change = ChangeModel.objects.get(pk=pk)
        change.delete()
        return redirect('itms:change_list')

class ChatTicketsView(LoginRequiredMixin, TemplateView):
    template_name = 'itms/chat_tickets.html'

    def post(self, request, *args, **kwargs):
        try:
            body = json.loads(request.body)
            query = body.get('query', '')
        except json.JSONDecodeError as e:
            logger.error(f"Erro ao decodificar JSON do chat: {str(e)}")
            return JsonResponse({'error': 'JSON inválido'}, status=400)

        if not query:
            logger.warning("Mensagem de chat de tickets vazia enviada.")
            return JsonResponse({'error': 'A pergunta não pode estar vazia'}, status=400)

        logger.info(f"Usuário '{request.user.username}' iniciou chat de tickets. Pergunta: '{query}'")

        # Fetch open tickets
        open_tickets = TicketModel.objects.exclude(status='concluido')
        tickets_list = []
        for t in open_tickets:
            tickets_list.append({
                'ticket_number': t.ticket_number,
                'client_name': t.client.nome_fantasia if t.client else 'Sem Cliente',
                'solicitante': t.solicitante or '',
                'tipo': t.get_tipo_display() or '',
                'categoria': t.categoria or '',
                'titulo': t.titulo or '',
                'descricao': t.descricao or '',
                'prioridade': t.get_prioridade_display() or '',
                'status': t.get_status_display() or '',
                'data_abertura': t.data_abertura.strftime('%d/%m/%Y %H:%M') if t.data_abertura else ''
            })

        # Prepare request for FastAPI microservice
        payload = {
            'query': query,
            'tickets': tickets_list
        }
        
        req_data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(
            'http://localhost:8001/v1/chat-tickets',
            data=req_data,
            headers={
                'Content-Type': 'application/json',
                'Authorization': 'Bearer erp-ufg-static-token-998877'
            },
            method='POST'
        )

        try:
            logger.info("Enviando requisição de chat de tickets para a API de IA...")
            with urllib.request.urlopen(req, timeout=30.0) as response:
                res_data = json.loads(response.read().decode('utf-8'))
                logger.info(f"Resposta de chat obtida com sucesso. Modelo de IA utilizado: {res_data.get('model_used')}")
                return JsonResponse({
                    'response': res_data.get('response', ''),
                    'model_used': res_data.get('model_used', '')
                })
        except urllib.error.HTTPError as e:
            try:
                err_msg = e.read().decode('utf-8')
                err_json = json.loads(err_msg)
                detail = err_json.get('detail', 'Erro no serviço de IA')
            except:
                detail = str(e)
            logger.error(f"Erro na resposta HTTP da API de IA: {detail}")
            return JsonResponse({'error': f'Erro no serviço de IA: {detail}'}, status=502)
        except urllib.error.URLError as e:
            logger.error(f"Erro de conexão com a API de IA na porta 8001: {str(e)}")
            return JsonResponse({'error': 'Não foi possível conectar ao serviço de IA. Verifique se ele está rodando na porta 8001.'}, status=503)
        except Exception as e:
            logger.error(f"Erro inesperado no chat de tickets: {str(e)}")
            return JsonResponse({'error': f'Erro inesperado: {str(e)}'}, status=500)

