from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from .models import Compte, Ecriture, Journal, Exercice
from .forms import CompteForm, EcritureForm, JournalForm, ExerciceForm


# ==================== DASHBOARD ====================

@login_required
def comptabilite_dashboard(request):
    """Tableau de bord comptable"""
    # Statistiques générales
    total_debit = Ecriture.objects.filter(type_ecriture='debit').aggregate(
        total=Sum('montant')
    )['total'] or 0
    
    total_credit = Ecriture.objects.filter(type_ecriture='credit').aggregate(
        total=Sum('montant')
    )['total'] or 0
    
    solde = total_debit - total_credit
    
    # Dernières écritures
    dernieres_ecritures = Ecriture.objects.select_related('compte', 'created_by')[:10]
    
    # Comptes principaux
    comptes_principaux = Compte.objects.filter(parent__isnull=True)[:10]
    
    # Exercice courant
    exercice_courant = Exercice.objects.filter(statut='ouvert').first()
    
    context = {
        'total_debit': total_debit,
        'total_credit': total_credit,
        'solde': solde,
        'dernieres_ecritures': dernieres_ecritures,
        'comptes_principaux': comptes_principaux,
        'exercice_courant': exercice_courant,
        'active_page': 'comptabilite'
    }
    
    return render(request, 'comptabilite/dashboard.html', context)


# ==================== ÉCRITURES ====================

@login_required
def liste_ecritures(request):
    """Liste des écritures comptables"""
    search = request.GET.get('search', '')
    compte_id = request.GET.get('compte', '')
    date_debut = request.GET.get('date_debut', '')
    date_fin = request.GET.get('date_fin', '')
    
    ecritures = Ecriture.objects.select_related('compte', 'created_by').all()
    
    if search:
        ecritures = ecritures.filter(
            Q(libelle__icontains=search) |
            Q(compte__numero__icontains=search) |
            Q(compte__libelle__icontains=search)
        )
    
    if compte_id:
        ecritures = ecritures.filter(compte_id=compte_id)
    
    if date_debut:
        ecritures = ecritures.filter(date__gte=date_debut)
    
    if date_fin:
        ecritures = ecritures.filter(date__lte=date_fin)
    
    # Pagination
    paginator = Paginator(ecritures.order_by('-date', '-created_at'), 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'ecritures': page_obj,
        'comptes': Compte.objects.all(),
        'search': search,
        'compte_id': compte_id,
        'date_debut': date_debut,
        'date_fin': date_fin,
        'active_page': 'comptabilite'
    }
    
    return render(request, 'comptabilite/ecritures.html', context)


@login_required
def ecriture_create(request):
    """Créer une nouvelle écriture"""
    if request.method == 'POST':
        form = EcritureForm(request.POST)
        if form.is_valid():
            ecriture = form.save(commit=False)
            ecriture.created_by = request.user
            ecriture.save()
            
            messages.success(request, 'Écriture créée avec succès.')
            return redirect('comptabilite:ecritures')
    else:
        form = EcritureForm()
    
    context = {
        'form': form,
        'title': 'Créer une écriture',
        'active_page': 'comptabilite'
    }
    
    return render(request, 'comptabilite/ecriture_form.html', context)


@login_required
def ecriture_edit(request, pk):
    """Éditer une écriture"""
    ecriture = get_object_or_404(Ecriture, pk=pk)
    
    if request.method == 'POST':
        form = EcritureForm(request.POST, instance=ecriture)
        if form.is_valid():
            form.save()
            messages.success(request, 'Écriture mise à jour avec succès.')
            return redirect('comptabilite:ecritures')
    else:
        form = EcritureForm(instance=ecriture)
    
    context = {
        'form': form,
        'ecriture': ecriture,
        'title': 'Éditer l\'écriture',
        'active_page': 'comptabilite'
    }
    
    return render(request, 'comptabilite/ecriture_form.html', context)


@login_required
def ecriture_delete(request, pk):
    """Supprimer une écriture"""
    ecriture = get_object_or_404(Ecriture, pk=pk)
    
    if request.method == 'POST':
        libelle = ecriture.libelle
        ecriture.delete()
        messages.success(request, f'Écriture "{libelle}" supprimée avec succès.')
        return redirect('comptabilite:ecritures')
    
    return render(request, 'comptabilite/confirm_delete.html', {'ecriture': ecriture})


# ==================== COMPTES ====================

@login_required
def liste_comptes(request):
    """Liste des comptes"""
    search = request.GET.get('search', '')
    type_filter = request.GET.get('type', '')
    
    comptes = Compte.objects.all()
    
    if search:
        comptes = comptes.filter(
            Q(numero__icontains=search) |
            Q(libelle__icontains=search)
        )
    
    if type_filter:
        comptes = comptes.filter(type_compte=type_filter)
    
    # Pagination
    paginator = Paginator(comptes.order_by('numero'), 30)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'comptes': page_obj,
        'search': search,
        'type_filter': type_filter,
        'active_page': 'comptabilite'
    }
    
    return render(request, 'comptabilite/comptes.html', context)


@login_required
def compte_detail(request, pk):
    """Détail d'un compte"""
    compte = get_object_or_404(Compte, pk=pk)
    
    # Écritures du compte
    ecritures = Ecriture.objects.filter(compte=compte).order_by('-date')
    
    # Calcul du solde
    solde_debit = Ecriture.objects.filter(
        compte=compte, type_ecriture='debit'
    ).aggregate(Sum('montant'))['montant__sum'] or 0
    
    solde_credit = Ecriture.objects.filter(
        compte=compte, type_ecriture='credit'
    ).aggregate(Sum('montant'))['montant__sum'] or 0
    
    solde_courant = compte.solde_initial + solde_debit - solde_credit
    
    context = {
        'compte': compte,
        'ecritures': ecritures[:50],
        'solde_debit': solde_debit,
        'solde_credit': solde_credit,
        'solde_courant': solde_courant,
        'active_page': 'comptabilite'
    }
    
    return render(request, 'comptabilite/compte_detail.html', context)


@login_required
def compte_create(request):
    """Créer un nouveau compte"""
    if request.method == 'POST':
        form = CompteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Compte créé avec succès.')
            return redirect('comptabilite:comptes')
    else:
        form = CompteForm()
    
    context = {
        'form': form,
        'title': 'Créer un compte',
        'active_page': 'comptabilite'
    }
    
    return render(request, 'comptabilite/compte_form.html', context)


# ==================== EXERCICES ====================

@login_required
def liste_exercices(request):
    """Liste des exercices"""
    exercices = Exercice.objects.all().order_by('-annee')
    
    context = {
        'exercices': exercices,
        'active_page': 'comptabilite'
    }
    
    return render(request, 'comptabilite/exercices.html', context)


@login_required
def exercice_create(request):
    """Créer un nouvel exercice"""
    if request.method == 'POST':
        form = ExerciceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Exercice créé avec succès.')
            return redirect('comptabilite:exercices')
    else:
        form = ExerciceForm()
    
    context = {
        'form': form,
        'title': 'Créer un exercice',
        'active_page': 'comptabilite'
    }
    
    return render(request, 'comptabilite/exercice_form.html', context)


@login_required
def exercice_close(request, pk):
    """Clôturer un exercice"""
    exercice = get_object_or_404(Exercice, pk=pk)
    
    if exercice.statut == 'cloture':
        messages.warning(request, 'Cet exercice est déjà clôturé.')
        return redirect('comptabilite:exercices')
    
    if request.method == 'POST':
        exercice.statut = 'cloture'
        exercice.save()
        messages.success(request, f'Exercice {exercice.annee} clôturé avec succès.')
        return redirect('comptabilite:exercices')
    
    return render(request, 'comptabilite/exercice_close_confirm.html', {'exercice': exercice})


# ==================== RAPPORTS ====================

@login_required
def rapport_bilan(request):
    """Rapport: Bilan comptable"""
    exercice_id = request.GET.get('exercice', '')
    
    # Récupérer les comptes par type
    actifs = Compte.objects.filter(type_compte='actif')
    passifs = Compte.objects.filter(type_compte='passif')
    
    context = {
        'actifs': actifs,
        'passifs': passifs,
        'exercice_id': exercice_id,
        'active_page': 'comptabilite'
    }
    
    return render(request, 'comptabilite/rapport_bilan.html', context)


@login_required
def rapport_cr(request):
    """Rapport: Compte de résultat"""
    exercice_id = request.GET.get('exercice', '')
    
    # Récupérer les comptes par type
    produits = Compte.objects.filter(type_compte='produit')
    charges = Compte.objects.filter(type_compte='charge')
    
    context = {
        'produits': produits,
        'charges': charges,
        'exercice_id': exercice_id,
        'active_page': 'comptabilite'
    }
    
    return render(request, 'comptabilite/rapport_cr.html', context)


@login_required
def rapport_balance(request):
    """Rapport: Balance des comptes"""
    exercice_id = request.GET.get('exercice', '')
    
    comptes = Compte.objects.all()
    
    # Calculer les balances pour chaque compte
    comptes_data = []
    for compte in comptes:
        debit = Ecriture.objects.filter(
            compte=compte, type_ecriture='debit'
        ).aggregate(Sum('montant'))['montant__sum'] or 0
        
        credit = Ecriture.objects.filter(
            compte=compte, type_ecriture='credit'
        ).aggregate(Sum('montant'))['montant__sum'] or 0
        
        solde = compte.solde_initial + debit - credit
        
        comptes_data.append({
            'compte': compte,
            'debit': debit,
            'credit': credit,
            'solde': solde
        })
    
    context = {
        'comptes_data': comptes_data,
        'exercice_id': exercice_id,
        'active_page': 'comptabilite'
    }
    
    return render(request, 'comptabilite/rapport_balance.html', context)

