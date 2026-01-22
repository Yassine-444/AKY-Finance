from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from django.http import HttpResponse
from datetime import datetime
from .models import Facture, Paiement, Devis, LigneFacture
from .forms import FactureForm, LigneFactureFormSet, PaiementForm, DevisForm


# ==================== FACTURES ====================

@login_required
def liste_factures(request):
    """Liste des factures avec filtres"""
    search = request.GET.get('search', '')
    statut_filter = request.GET.get('statut', '')
    client_filter = request.GET.get('client', '')
    
    factures = Facture.objects.select_related('client', 'created_by').all()
    
    if search:
        factures = factures.filter(
            Q(numero__icontains=search) |
            Q(client__nom__icontains=search) |
            Q(client__prenom__icontains=search)
        )
    
    if statut_filter:
        factures = factures.filter(statut=statut_filter)
    
    if client_filter:
        factures = factures.filter(client_id=client_filter)
    
    # Pagination
    paginator = Paginator(factures.order_by('-date_emission'), 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    # Statistiques
    stats = {
        'total': factures.count(),
        'payees': factures.filter(statut='payee').count(),
        'impayees': factures.filter(statut='impayee').count(),
        'total_ttc': factures.aggregate(Sum('montant_ttc'))['montant_ttc__sum'] or 0,
    }
    
    from core.models import Client
    context = {
        'factures': page_obj,
        'search': search,
        'statut_filter': statut_filter,
        'client_filter': client_filter,
        'clients': Client.objects.all(),
        'stats': stats,
        'active_page': 'facturation'
    }
    
    return render(request, 'facturation/list.html', context)


@login_required
def facture_detail(request, pk):
    """Détail d'une facture"""
    facture = get_object_or_404(Facture, pk=pk)
    lignes = facture.lignes.all().order_by('ordre')
    paiements = facture.paiements.all().order_by('-date_paiement')
    
    context = {
        'facture': facture,
        'lignes': lignes,
        'paiements': paiements,
        'active_page': 'facturation'
    }
    
    return render(request, 'facturation/detail.html', context)


@login_required
def facture_create(request):
    """Créer une nouvelle facture"""
    if request.method == 'POST':
        form = FactureForm(request.POST)
        formset = LigneFactureFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            facture = form.save(commit=False)
            facture.created_by = request.user
            # Générer numéro
            year = datetime.now().year
            count = Facture.objects.filter(numero__startswith=f'FAC-{year}').count()
            facture.numero = f'FAC-{year}-{count+1:04d}'
            facture.save()
            
            formset.instance = facture
            formset.save()
            
            messages.success(request, f'Facture {facture.numero} créée avec succès.')
            return redirect('facturation:factures')
    else:
        form = FactureForm()
        formset = LigneFactureFormSet()
    
    context = {
        'form': form,
        'formset': formset,
        'title': 'Créer une facture',
        'active_page': 'facturation'
    }
    
    return render(request, 'facturation/form.html', context)


@login_required
def facture_edit(request, pk):
    """Éditer une facture"""
    facture = get_object_or_404(Facture, pk=pk)
    
    if facture.statut == 'payee':
        messages.error(request, 'Impossible de modifier une facture payée.')
        return redirect('facturation:facture_detail', pk=pk)
    
    if request.method == 'POST':
        form = FactureForm(request.POST, instance=facture)
        formset = LigneFactureFormSet(request.POST, instance=facture)
        
        if form.is_valid() and formset.is_valid():
            facture = form.save()
            formset.save()
            
            messages.success(request, 'Facture mise à jour avec succès.')
            return redirect('facturation:facture_detail', pk=facture.pk)
    else:
        form = FactureForm(instance=facture)
        formset = LigneFactureFormSet(instance=facture)
    
    context = {
        'form': form,
        'formset': formset,
        'facture': facture,
        'title': 'Éditer la facture',
        'active_page': 'facturation'
    }
    
    return render(request, 'facturation/form.html', context)


@login_required
def facture_delete(request, pk):
    """Supprimer une facture"""
    facture = get_object_or_404(Facture, pk=pk)
    
    if facture.statut in ['payee', 'envoyee']:
        messages.error(request, 'Impossible de supprimer une facture envoyée ou payée.')
        return redirect('facturation:facture_detail', pk=pk)
    
    if request.method == 'POST':
        numero = facture.numero
        facture.delete()
        messages.success(request, f'Facture {numero} supprimée avec succès.')
        return redirect('facturation:factures')
    
    return render(request, 'facturation/confirm_delete.html', {'facture': facture})


@login_required
def paiement_create(request, pk):
    """Enregistrer un paiement"""
    facture = get_object_or_404(Facture, pk=pk)
    
    if request.method == 'POST':
        form = PaiementForm(request.POST)
        if form.is_valid():
            paiement = form.save(commit=False)
            paiement.facture = facture
            paiement.created_by = request.user
            paiement.save()
            
            messages.success(request, f'Paiement de {paiement.montant}€ enregistré.')
            return redirect('facturation:facture_detail', pk=pk)
    else:
        form = PaiementForm()
    
    context = {
        'form': form,
        'facture': facture,
        'title': 'Enregistrer un paiement',
        'active_page': 'facturation'
    }
    
    return render(request, 'facturation/paiement.html', context)


@login_required
def liste_paiements(request):
    """Liste des paiements"""
    paiements = Paiement.objects.select_related('facture', 'created_by').all()
    
    mode_filter = request.GET.get('mode', '')
    if mode_filter:
        paiements = paiements.filter(mode_paiement=mode_filter)
    
    paginator = Paginator(paiements.order_by('-date_paiement'), 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'paiements': page_obj,
        'mode_filter': mode_filter,
        'active_page': 'facturation'
    }
    
    return render(request, 'facturation/paiements_list.html', context)


# ==================== DEVIS ====================

@login_required
def liste_devis(request):
    """Liste des devis"""
    search = request.GET.get('search', '')
    statut_filter = request.GET.get('statut', '')
    
    devis_list = Devis.objects.select_related('client', 'created_by').all()
    
    if search:
        devis_list = devis_list.filter(
            Q(numero__icontains=search) |
            Q(client__nom__icontains=search) |
            Q(client__prenom__icontains=search)
        )
    
    if statut_filter:
        devis_list = devis_list.filter(statut=statut_filter)
    
    paginator = Paginator(devis_list.order_by('-date_emission'), 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'devis_list': page_obj,
        'search': search,
        'statut_filter': statut_filter,
        'active_page': 'facturation'
    }
    
    return render(request, 'facturation/devis_list.html', context)


@login_required
def devis_detail(request, pk):
    """Détail d'un devis"""
    devis = get_object_or_404(Devis, pk=pk)
    
    context = {
        'devis': devis,
        'active_page': 'facturation'
    }
    
    return render(request, 'facturation/devis_detail.html', context)


@login_required
def devis_create(request):
    """Créer un nouveau devis"""
    if request.method == 'POST':
        form = DevisForm(request.POST)
        
        if form.is_valid():
            devis = form.save(commit=False)
            devis.created_by = request.user
            # Générer numéro
            year = datetime.now().year
            count = Devis.objects.filter(numero__startswith=f'DV-{year}').count()
            devis.numero = f'DV-{year}-{count+1:04d}'
            devis.save()
            
            messages.success(request, f'Devis {devis.numero} créé avec succès.')
            return redirect('facturation:devis_detail', pk=devis.pk)
    else:
        form = DevisForm()
    
    context = {
        'form': form,
        'title': 'Créer un devis',
        'active_page': 'facturation'
    }
    
    return render(request, 'facturation/devis_form.html', context)


@login_required
def devis_to_facture(request, pk):
    """Convertir un devis en facture"""
    devis = get_object_or_404(Devis, pk=pk)
    
    if devis.statut != 'accepte':
        messages.error(request, 'Seul un devis accepté peut être converti en facture.')
        return redirect('facturation:devis_detail', pk=pk)
    
    # Créer la facture depuis le devis
    facture = Facture.objects.create(
        client=devis.client,
        date_emission=datetime.now().date(),
        date_echeance=devis.date_validite,
        montant_ht=devis.montant_ht,
        taux_tva=devis.taux_tva,
        montant_tva=devis.montant_tva,
        montant_ttc=devis.montant_ttc,
        type_facture='standard',
        notes=devis.notes,
        conditions_paiement=devis.conditions,
        created_by=request.user,
    )
    
    year = datetime.now().year
    count = Facture.objects.filter(numero__startswith=f'FAC-{year}').count()
    facture.numero = f'FAC-{year}-{count+1:04d}'
    facture.save()
    
    devis.statut = 'accepte'
    devis.save()
    
    messages.success(request, f'Facture {facture.numero} créée à partir du devis {devis.numero}.')
    return redirect('facturation:facture_detail', pk=facture.pk)

