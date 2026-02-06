"""
test_utils.py - Utilitaires pour les tests
"""
from django.contrib.auth.models import User
from django.utils.timezone import now
from shop.models import Etablissement


def create_etablissement_for_test(**kwargs):
    """
    Crée un établissement pour les tests en contournant le problème de save()
    """
    # Valeurs par défaut
    defaults = {
        'username': 'test_etab_user',
        'email': 'etab@test.com',
        'password': 'testpass123',
        'first_name': 'Test',
        'last_name': 'Etablissement',
        'nom': 'Établissement Test',
        'description': 'Description test',
        'adresse': '123 Rue Test',
        'pays': 'CI',
        'contact_1': '0123456789',
    }
    defaults.update(kwargs)
    
    # Créer l'utilisateur
    user = User.objects.create_user(
        username=defaults['username'],
        email=defaults['email'],
        password=defaults['password'],
        first_name=defaults['first_name'],
        last_name=defaults['last_name']
    )
    
    # Créer la catégorie si nécessaire
    from shop.models import CategorieEtablissement
    categorie, _ = CategorieEtablissement.objects.get_or_create(
        nom='Restaurant',
        defaults={'description': 'Restaurant test'}
    )
    
    # Créer l'établissement en utilisant force_insert=True
    # et en contournant la méthode save() problématique
    etablissement = Etablissement(
        user=user,
        nom=defaults['nom'],
        description=defaults['description'],
        categorie=categorie,
        adresse=defaults['adresse'],
        pays=defaults['pays'],
        contact_1=defaults['contact_1'],
        email=defaults['email'],
        logo='logos/test.jpg',
        couverture='couvertures/test.jpg',
        code_acces='TEST123',
        date_add=now(),  # Ajout de la valeur par défaut pour date_add
        date_update=now()  # Ajout de la valeur par défaut pour date_update
    )
    
    # Sauvegarder sans déclencher les hooks problématiques
    etablissement.save_base(raw=True, force_insert=True)
    
    return etablissement


def create_produit_for_test(etablissement=None, **kwargs):
    """
    Crée un produit pour les tests
    """
    if etablissement is None:
        etablissement = create_etablissement_for_test()
    
    # Valeurs par défaut
    defaults = {
        'nom': 'Produit Test',
        'description': 'Description produit test',
        'description_deal': 'Deal test',
        'prix': 5000,
        'quantite': 100,
    }
    defaults.update(kwargs)
    
    from shop.models import CategorieProduit, Produit
    
    # Créer la catégorie de produit
    categorie_produit, _ = CategorieProduit.objects.get_or_create(
        nom='Fastfood',
        defaults={
            'description': 'Produits fastfood',
            'categorie': etablissement.categorie
        }
    )
    
    # Créer le produit
    produit = Produit.objects.create(
        etablissement=etablissement,
        categorie=categorie_produit,
        **defaults
    )
    
    return produit