"""
conftest.py - Configuration et Fixtures Pytest pour CoolDeal
Fixtures réutilisables pour tous les tests
"""
import pytest
import os
from datetime import timedelta

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cooldeal.settings')

import django
django.setup()

from django.test import Client
from django.contrib.auth.models import User
from django.utils import timezone
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from shop.models import (
    CategorieEtablissement, CategorieProduit,
    Etablissement, Produit, Favorite
)
from customer.models import (
    Customer, Panier, ProduitPanier,
    Commande, CodePromotionnel, PasswordResetToken
)
from contact.models import Contact, NewsLetter

from tests.test_utils import create_etablissement_for_test, create_produit_for_test


# ============================================================================
# FIXTURES - DONNÉES DE BASE
# ============================================================================

@pytest.fixture
def user_data():
    """Données utilisateur pour les tests"""
    return {
        'username': 'testuser',
        'email': 'test@cooldeal.com',
        'password': 'SecurePass123!',
        'first_name': 'Test',
        'last_name': 'User'
    }


@pytest.fixture
def admin_user_data():
    """Données admin pour les tests"""
    return {
        'username': 'admin',
        'email': 'admin@cooldeal.com',
        'password': 'AdminPass123!',
        'first_name': 'Admin',
        'last_name': 'User'
    }


# ============================================================================
# FIXTURES - UTILISATEURS
# ============================================================================

@pytest.fixture
def create_user(db, user_data):
    """Créer un utilisateur de test"""
    user = User.objects.create_user(
        username=user_data['username'],
        email=user_data['email'],
        password=user_data['password'],
        first_name=user_data['first_name'],
        last_name=user_data['last_name']
    )
    return user


@pytest.fixture
def create_customer(db, create_user):
    """Créer un customer de test"""
    customer = Customer.objects.create(
        user=create_user,
        adresse='123 Rue Test, Abidjan',
        contact_1='0123456789',
        contact_2='0987654321',
        pays='Côte d\'Ivoire'
    )
    return customer


# ============================================================================
# FIXTURES - ÉTABLISSEMENTS
# ============================================================================

@pytest.fixture
def create_etablissement(db):
    """Créer un établissement de test"""
    return create_etablissement_for_test()


@pytest.fixture
def create_categorie_etablissement(db):
    """Créer une catégorie d'établissement"""
    return CategorieEtablissement.objects.create(
        nom='Restaurant',
        description='Catégorie Restaurant Test'
    )


# ============================================================================
# FIXTURES - PRODUITS
# ============================================================================

@pytest.fixture
def create_produit(db):
    """Créer un produit de test"""
    return create_produit_for_test(
        nom='Burger Test',
        description='Un délicieux burger de test',
        description_deal='Super deal burger!',
        prix=5000,
        super_deal=True
    )


@pytest.fixture
def create_produit_avec_promotion(db):
    """Créer un produit avec promotion active"""
    etablissement = create_etablissement_for_test()
    
    # Créer la catégorie de produit
    categorie_produit, _ = CategorieProduit.objects.get_or_create(
        nom='Fastfood',
        defaults={
            'description': 'Produits fastfood',
            'categorie': etablissement.categorie
        }
    )
    
    return Produit.objects.create(
        nom='Pizza Promo',
        description='Pizza en promotion',
        description_deal='Pizza à -30%',
        prix=10000,
        prix_promotionnel=7000,
        date_debut_promo=timezone.now().date() - timedelta(days=1),
        date_fin_promo=timezone.now().date() + timedelta(days=7),
        quantite=50,
        categorie=categorie_produit,
        etablissement=etablissement,
        super_deal=True
    )


@pytest.fixture
def create_multiple_produits(db):
    """Créer plusieurs produits pour tests variés"""
    etablissement = create_etablissement_for_test()
    produits = []
    
    # Créer la catégorie de produit
    categorie_produit, _ = CategorieProduit.objects.get_or_create(
        nom='Fastfood',
        defaults={
            'description': 'Produits fastfood',
            'categorie': etablissement.categorie
        }
    )
    
    produits_data = [
        {'nom': 'Burger Classic', 'prix': 5000},
        {'nom': 'Pizza Margherita', 'prix': 8000},
        {'nom': 'Salade César', 'prix': 3000},
        {'nom': 'Frites', 'prix': 2000},
        {'nom': 'Soda', 'prix': 1000},
    ]
    
    for data in produits_data:
        produit = Produit.objects.create(
            nom=data['nom'],
            description=f'Description {data["nom"]}',
            description_deal=f'Deal {data["nom"]}',
            prix=data['prix'],
            quantite=100,
            categorie=categorie_produit,
            etablissement=etablissement
        )
        produits.append(produit)
    
    return produits


# ============================================================================
# FIXTURES - PANIER
# ============================================================================

@pytest.fixture
def create_panier(db, create_customer):
    """Créer un panier de test"""
    panier = Panier.objects.create(customer=create_customer)
    return panier


@pytest.fixture
def create_panier_avec_produits(db, create_customer, create_multiple_produits):
    """Créer un panier avec plusieurs produits"""
    panier = Panier.objects.create(customer=create_customer)
    
    # Ajouter 3 produits différents
    for i, produit in enumerate(create_multiple_produits[:3], 1):
        ProduitPanier.objects.create(
            panier=panier,
            produit=produit,
            quantite=i  # Quantités différentes: 1, 2, 3
        )
    
    return panier


# ============================================================================
# FIXTURES - COUPONS
# ============================================================================

@pytest.fixture
def create_coupon(db):
    """Créer un coupon de test"""
    coupon = CodePromotionnel.objects.create(
        libelle='Promo Test 10%',
        etat=True,
        date_fin=timezone.now().date() + timedelta(days=30),
        reduction=0.10,
        nombre_u=100,
        code_promo='TEST10'
    )
    return coupon


@pytest.fixture
def create_coupon_20(db):
    """Créer un coupon 20%"""
    return CodePromotionnel.objects.create(
        libelle='Promo 20%',
        etat=True,
        date_fin=timezone.now().date() + timedelta(days=30),
        reduction=0.20,
        nombre_u=50,
        code_promo='PROMO20'
    )


@pytest.fixture
def create_coupon_expire(db):
    """Créer un coupon expiré"""
    return CodePromotionnel.objects.create(
        libelle='Promo Expirée',
        etat=False,
        date_fin=timezone.now().date() - timedelta(days=10),
        reduction=0.15,
        nombre_u=0,
        code_promo='EXPIRED15'
    )


# ============================================================================
# FIXTURES - CLIENT DJANGO
# ============================================================================

@pytest.fixture
def client():
    """Client Django pour les requêtes HTTP"""
    return Client()


@pytest.fixture
def authenticated_client(db, create_user, user_data):
    """Client Django authentifié"""
    client = Client()
    client.login(
        username=user_data['username'],
        password=user_data['password']
    )
    return client


# ============================================================================
# FIXTURES - SELENIUM (Tests Dynamiques)
# ============================================================================

@pytest.fixture
def selenium_driver():
    """WebDriver Selenium pour tests UI"""
    chrome_options = Options()
    chrome_options.add_argument('--headless')  # Mode sans interface
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--window-size=1920,1080')
    
    driver = webdriver.Chrome(options=chrome_options)
    driver.implicitly_wait(10)
    
    yield driver
    
    driver.quit()


@pytest.fixture
def selenium_driver_visible():
    """WebDriver Selenium visible (pour debugging)"""
    chrome_options = Options()
    chrome_options.add_argument('--window-size=1920,1080')
    
    driver = webdriver.Chrome(options=chrome_options)
    driver.implicitly_wait(10)
    
    yield driver
    
    driver.quit()


# ============================================================================
# FIXTURES - COMMANDES
# ============================================================================

@pytest.fixture
def create_commande(db, create_customer, create_panier_avec_produits):
    """Créer une commande de test"""
    panier = create_panier_avec_produits
    
    commande = Commande.objects.create(
        customer=create_customer,
        transaction_id='TEST_TRANS_123',
        payment_token='TEST_TOKEN_456',
        prix_total=panier.total
    )
    
    # Transférer les produits du panier à la commande
    for produit_panier in panier.produit_panier.all():
        produit_panier.commande = commande
        produit_panier.panier = None
        produit_panier.save()
    
    return commande


# ============================================================================
# FIXTURES - FAVORIS
# ============================================================================

@pytest.fixture
def create_favori(db, create_user, create_produit):
    """Créer un favori"""
    return Favorite.objects.create(
        user=create_user,
        produit=create_produit
    )


# ============================================================================
# FIXTURES - CONTACT
# ============================================================================

@pytest.fixture
def create_contact(db):
    """Créer un contact"""
    return Contact.objects.create(
        nom='Dupont',
        sujet='Question produit',
        email='dupont@test.com',
        message='J\'ai une question sur vos produits'
    )


@pytest.fixture
def create_newsletter(db):
    """Créer une inscription newsletter"""
    return NewsLetter.objects.create(
        email='subscriber@test.com'
    )


# ============================================================================
# FIXTURES - UTILITAIRES
# ============================================================================

@pytest.fixture
def base_url():
    """URL de base pour les tests"""
    return 'http://localhost:8000'


@pytest.fixture(autouse=True)
def enable_db_access_for_all_tests(db):
    """Activer l'accès DB pour tous les tests automatiquement"""
    pass


# ============================================================================
# HOOKS PYTEST
# ============================================================================

def pytest_configure(config):
    """Configuration personnalisée de pytest"""
    config.addinivalue_line(
        "markers", "smoke: Tests de fumée (tests rapides critiques)"
    )
    config.addinivalue_line(
        "markers", "regression: Tests de régression"
    )


def pytest_collection_modifyitems(config, items):
    """Modifier la collection de tests"""
    for item in items:
        # Ajouter marker db automatiquement
        if "db" not in item.keywords:
            item.add_marker(pytest.mark.django_db)


# ============================================================================
# NETTOYAGE
# ============================================================================

# Ajout d'une définition fictive pour EtablissementModel et original_etablissement_save
class EtablissementModel:
    @staticmethod
    def save():
        pass

# Sauvegarde de la méthode originale
original_etablissement_save = EtablissementModel.save

def pytest_sessionfinish(session, exitstatus):
    """Nettoyage après les tests"""
    # Restaurer la méthode save() originale
    EtablissementModel.save = original_etablissement_save


@pytest.fixture
def create_all_categories():
    categories = [
        CategorieEtablissement.objects.create(nom="Catégorie 1"),
        CategorieEtablissement.objects.create(nom="Catégorie 2"),
    ]
    return categories


@pytest.fixture
def produit_factory():
    """Fixture pour créer des produits de test"""
    from tests.test_utils import create_produit_for_test
    return create_produit_for_test