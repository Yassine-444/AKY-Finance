from django.urls import path
from . import views

app_name = 'comptabilite'

urlpatterns = [
    # Dashboard
    path('', views.comptabilite_dashboard, name='dashboard'),
    
    # Écritures
    path('ecritures/', views.liste_ecritures, name='ecritures'),
    path('ecritures/create/', views.ecriture_create, name='ecriture_create'),
    path('ecritures/<int:pk>/edit/', views.ecriture_edit, name='ecriture_edit'),
    path('ecritures/<int:pk>/delete/', views.ecriture_delete, name='ecriture_delete'),
    
    # Comptes
    path('comptes/', views.liste_comptes, name='comptes'),
    path('comptes/<int:pk>/', views.compte_detail, name='compte_detail'),
    path('comptes/create/', views.compte_create, name='compte_create'),
    
    # Exercices
    path('exercices/', views.liste_exercices, name='exercices'),
    path('exercices/create/', views.exercice_create, name='exercice_create'),
    path('exercices/<int:pk>/close/', views.exercice_close, name='exercice_close'),
    
    # Rapports
    path('rapports/bilan/', views.rapport_bilan, name='bilan'),
    path('rapports/compte-resultat/', views.rapport_cr, name='compte_resultat'),
    path('rapports/balance/', views.rapport_balance, name='balance'),
]
