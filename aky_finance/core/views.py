# core/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.http import JsonResponse
from .models import Client, Message, DashboardStats, ClientReport
from .forms import LoginForm, ClientForm
import json


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            remember_me = form.cleaned_data.get('remember_me', False)
            
            # Authentification par email
            from django.contrib.auth import get_user_model
            User = get_user_model()
            try:
                user = User.objects.get(email=email)
                user = authenticate(request, username=user.username, password=password)
                if user:
                    login(request, user)
                    if not remember_me:
                        request.session.set_expiry(0)
                    return redirect('dashboard')
                else:
                    messages.error(request, 'Email ou mot de passe incorrect.')
            except User.DoesNotExist:
                messages.error(request, 'Email ou mot de passe incorrect.')
    else:
        form = LoginForm()
    
    return render(request, 'auth/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard_view(request):
    # Récupérer les statistiques
    stats = DashboardStats.objects.first() or DashboardStats()
    
    # Données pour le graphique (12 mois)
    reports = ClientReport.objects.all()[:12]
    chart_data = {
        'labels': [r.month.strftime('%b') for r in reports],
        'values': [r.client_count for r in reports]
    }
    
    # Calcul des pourcentages de variation (mock data pour l'exemple)
    context = {
        'stats': stats,
        'chart_data': json.dumps(chart_data),
        'sessions_actives': 132,
        'sessions_trend': 17,
        'nouveaux_clients': 23,
        'nouveaux_trend': -9,
        'total_clients': 864,
        'total_trend': 13,
        'sessions_terminees': 47,
        'terminees_trend': 31,
        'sante': 4682,
        'famille': 124063,
        'retraite': 632023,
        'education': 15432,
        'revenus_data': [
            {'label': '€ 0 - € 20.000', 'value': 20, 'color': '#2563eb'},
            {'label': '€ 20.000 - € 30.000', 'value': 25, 'color': '#10b981'},
            {'label': '€ 30.000 - € 60.000', 'value': 40, 'color': '#f59e0b'},
            {'label': 'plus de € 60.000', 'value': 15, 'color': '#f97316'},
        ],
        'active_page': 'dashboard'
    }
    
    return render(request, 'dashboard/index.html', context)


@login_required
def inbox_view(request):
    filter_type = request.GET.get('filter', 'all')
    
    messages_qs = Message.objects.all()
    
    if filter_type == 'actualites':
        messages_qs = messages_qs.filter(message_type='actualites')
    elif filter_type == 'promotions':
        messages_qs = messages_qs.filter(message_type='promotion')
    elif filter_type == 'nouveau':
        messages_qs = messages_qs.filter(message_type='nouveau')
    
    # Pagination
    paginator = Paginator(messages_qs, 12)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    # Compteurs
    nouveau_count = Message.objects.filter(message_type='nouveau').count()
    promo_count = Message.objects.filter(message_type='promotion').count()
    
    context = {
        'messages': page_obj,
        'filter': filter_type,
        'nouveau_count': nouveau_count,
        'promo_count': promo_count,
        'total_count': messages_qs.count(),
        'active_page': 'inbox'
    }
    
    return render(request, 'inbox/index.html', context)


@login_required
def clients_view(request):
    search = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    
    clients = Client.objects.all()
    
    if search:
        clients = clients.filter(
            Q(nom__icontains=search) |
            Q(prenom__icontains=search) |
            Q(email__icontains=search)
        )
    
    if status_filter:
        clients = clients.filter(statut=status_filter)
    
    # Pagination
    paginator = Paginator(clients, 12)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'clients': page_obj,
        'search': search,
        'status_filter': status_filter,
        'total_count': clients.count(),
        'active_page': 'clients'
    }
    
    return render(request, 'clients/index.html', context)


@login_required(login_url="login")
def client_create(request):
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Client ajouté avec succès.')
            return redirect('clients')
        else:
            messages.error(request, '❌ Le formulaire contient des erreurs.')
            print(form.errors)  # debug
    else:
        form = ClientForm()

    return render(request, 'clients/form.html', {
        'form': form,
        'title': 'Ajouter un client',
        'active_page': 'clients'
    })


@login_required
def client_export(request):
    import csv
    from django.http import HttpResponse
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="clients.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Nom', 'Prénom', 'Email', 'Téléphone', 'Adresse', 'Statut', 'Date'])
    
    for client in Client.objects.all():
        writer.writerow([
            client.nom,
            client.prenom,
            client.email,
            client.telephone,
            client.adresse,
            client.get_statut_display(),
            client.created_at.strftime('%d/%m/%Y')
        ])
    
    return response


@login_required
def client_detail(request, client_id):
    """View for client detail page"""
    client = get_object_or_404(Client, id=client_id)
    
    context = {
        'client': client,
        'active_page': 'clients'
    }
    
    return render(request, 'clients/detail.html', context)


@login_required
def client_financials(request, client_id):
    """View for client financial details page"""
    client = get_object_or_404(Client, id=client_id)
    
    context = {
        'client': client,
        'active_page': 'clients'
    }
    
    return render(request, 'clients/financials.html', context)


@login_required
def client_edit(request, client_id):
    """View for editing client"""
    client = get_object_or_404(Client, id=client_id)
    
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, 'Client mis à jour avec succès.')
            return redirect('client_detail', client_id=client.id)
    else:
        form = ClientForm(instance=client)
    
    return render(request, 'clients/form.html', {
        'form': form, 
        'title': f'Éditer {client.full_name}'
    })


@login_required
def pricing_view(request):
    """View for pricing page"""
    context = {
        'active_page': 'pricing'
    }
    
    return render(request, 'facturation/pricing.html', context)