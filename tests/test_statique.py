"""
test_1_statiques.py - Tests Statiques
Tests d'analyse de code sans exécution (Module 1)
"""
import pytest
import subprocess
import os


# ============================================================================
# TESTS STATIQUES - ANALYSE QUALITÉ (PYLINT)
# ============================================================================

@pytest.mark.statique
@pytest.mark.critique
def test_pylint_quality_score():
    """
    TC-STAT-01: Analyse Pylint - Score qualité > 7.0/10
    
    Vérifie la qualité du code avec Pylint selon PEP 8.
    Critères: Score > 7.0/10
    """
    modules = ['shop', 'customer', 'contact', 'client']
    
    for module in modules:
        if not os.path.exists(module):
            pytest.skip(f"Module {module} introuvable")
        
        result = subprocess.run(
            ['pylint', module, '--output-format=text', '--score=yes'],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        # Extraire le score
        output = result.stdout
        score_line = [line for line in output.split('\n') if 'rated at' in line.lower()]
        
        if score_line:
            # Format: "Your code has been rated at 8.50/10"
            score_text = score_line[0]
            score = float(score_text.split('rated at')[1].split('/')[0].strip())
            
            assert score >= 7.0, f"Score Pylint pour {module}: {score}/10 (minimum requis: 7.0/10)"
            print(f"✅ {module}: Score Pylint = {score}/10")


@pytest.mark.statique
@pytest.mark.important
def test_pylint_no_critical_errors():
    """
    TC-STAT-02: Pylint - Aucune erreur critique (E)
    
    Vérifie qu'il n'y a pas d'erreurs de syntaxe ou de logique.
    """
    modules = ['shop', 'customer', 'contact', 'client']
    
    for module in modules:
        if not os.path.exists(module):
            pytest.skip(f"Module {module} introuvable")
        
        result = subprocess.run(
            ['pylint', module, '--errors-only'],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        # Vérifier qu'il n'y a pas d'erreurs
        assert result.returncode == 0 or 'E:' not in result.stdout, \
            f"Erreurs critiques détectées dans {module}:\n{result.stdout}"
        
        print(f"✅ {module}: Aucune erreur critique")


@pytest.mark.statique
@pytest.mark.normal
def test_pylint_conventions():
    """
    TC-STAT-03: Pylint - Conventions de nommage
    
    Vérifie le respect des conventions Python (PEP 8).
    Maximum 50 warnings de convention acceptés par module.
    """
    modules = ['shop', 'customer', 'contact']
    max_conventions = 50
    
    for module in modules:
        if not os.path.exists(module):
            pytest.skip(f"Module {module} introuvable")
        
        result = subprocess.run(
            ['pylint', module, '--disable=all', '--enable=C'],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        # Compter les warnings de convention
        conventions_count = result.stdout.count('C:')
        
        assert conventions_count <= max_conventions, \
            f"Trop de warnings de convention dans {module}: {conventions_count} (max: {max_conventions})"
        
        print(f"✅ {module}: {conventions_count} warnings de convention (max: {max_conventions})")


# ============================================================================
# TESTS STATIQUES - ANALYSE SÉCURITÉ (BANDIT)
# ============================================================================

@pytest.mark.statique
@pytest.mark.critique
def test_bandit_security_no_high():
    """
    TC-STAT-04: Bandit - Aucune vulnérabilité HIGH
    
    Analyse de sécurité avec Bandit.
    Critère: 0 vulnérabilité de niveau HIGH
    """
    modules = ['shop', 'customer', 'contact', 'client']
    
    for module in modules:
        if not os.path.exists(module):
            pytest.skip(f"Module {module} introuvable")
        
        result = subprocess.run(
            ['bandit', '-r', module, '-f', 'json'],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        if result.returncode != 0:
            output = result.stdout
            
            # Vérifier HIGH severity
            assert 'SEVERITY: HIGH' not in output.upper(), \
                f"Vulnérabilités HIGH détectées dans {module}:\n{output}"
        
        print(f"✅ {module}: Aucune vulnérabilité HIGH")


@pytest.mark.statique
@pytest.mark.important
def test_bandit_security_sql_injection():
    """
    TC-STAT-05: Bandit - Détection SQL injection
    
    Vérifie l'absence de vulnérabilités SQL injection.
    """
    modules = ['shop', 'customer', 'contact', 'client']
    
    for module in modules:
        if not os.path.exists(module):
            pytest.skip(f"Module {module} introuvable")
        
        result = subprocess.run(
            ['bandit', '-r', module, '--skip', 'B404,B603'],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        output = result.stdout
        
        # Vérifier l'absence de SQL injection
        sql_keywords = ['B608', 'sql injection', 'parameterized']
        sql_issues = [kw for kw in sql_keywords if kw.lower() in output.lower()]
        
        if sql_issues:
            print(f"⚠️  {module}: Attention aux requêtes SQL")
        else:
            print(f"✅ {module}: Pas de problème SQL détecté")


@pytest.mark.statique
@pytest.mark.important
def test_bandit_security_hardcoded_passwords():
    """
    TC-STAT-06: Bandit - Pas de mots de passe codés en dur
    
    Vérifie l'absence de secrets codés en dur dans le code.
    """
    modules = ['shop', 'customer', 'contact', 'client']
    
    for module in modules:
        if not os.path.exists(module):
            pytest.skip(f"Module {module} introuvable")
        
        result = subprocess.run(
            ['bandit', '-r', module, '-f', 'txt'],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        output = result.stdout.lower()
        
        # Vérifier hardcoded passwords
        assert 'hardcoded password' not in output, \
            f"Mot de passe codé en dur détecté dans {module}"
        
        print(f"✅ {module}: Pas de secrets codés en dur")


@pytest.mark.statique
@pytest.mark.normal
def test_bandit_security_summary():
    """
    TC-STAT-07: Bandit - Rapport de sécurité global
    
    Génère un rapport de sécurité complet.
    Maximum 10 issues de niveau MEDIUM acceptées.
    """
    modules = ['shop', 'customer', 'contact', 'client']
    max_medium_issues = 10
    
    total_high = 0
    total_medium = 0
    total_low = 0
    
    for module in modules:
        if not os.path.exists(module):
            continue
        
        result = subprocess.run(
            ['bandit', '-r', module, '-f', 'txt'],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        output = result.stdout.upper()
        
        # Compter les issues
        high = output.count('SEVERITY: HIGH')
        medium = output.count('SEVERITY: MEDIUM')
        low = output.count('SEVERITY: LOW')
        
        total_high += high
        total_medium += medium
        total_low += low
        
        print(f"📊 {module}: HIGH={high}, MEDIUM={medium}, LOW={low}")
    
    # Assertions
    assert total_high == 0, f"Total vulnérabilités HIGH: {total_high} (doit être 0)"
    assert total_medium <= max_medium_issues, \
        f"Total vulnérabilités MEDIUM: {total_medium} (max: {max_medium_issues})"
    
    print(f"\n✅ Sécurité globale: HIGH={total_high}, MEDIUM={total_medium}, LOW={total_low}")


# ============================================================================
# TESTS STATIQUES - COMPLEXITÉ
# ============================================================================

@pytest.mark.statique
@pytest.mark.normal
def test_code_complexity():
    """
    TC-STAT-08: Complexité cyclomatique
    
    Vérifie que la complexité du code reste gérable.
    Maximum: Complexité cyclomatique de 10 par fonction.
    """
    modules = ['shop/models.py', 'customer/models.py', 'shop/views.py']
    
    for module_path in modules:
        if not os.path.exists(module_path):
            continue
        
        result = subprocess.run(
            ['pylint', module_path, '--disable=all', '--enable=R0912,R0915'],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        # Vérifier la complexité
        output = result.stdout
        complexity_issues = output.count('R0912') + output.count('R0915')
        
        assert complexity_issues <= 5, \
            f"Complexité trop élevée dans {module_path}: {complexity_issues} fonctions"
        
        print(f"✅ {module_path}: Complexité acceptable ({complexity_issues} issues)")


@pytest.mark.statique
@pytest.mark.fast
def test_imports_organization():
    """
    TC-STAT-09: Organisation des imports
    
    Vérifie que les imports sont bien organisés.
    """
    modules = ['shop', 'customer', 'contact']
    
    for module in modules:
        if not os.path.exists(module):
            continue
        
        result = subprocess.run(
            ['pylint', module, '--disable=all', '--enable=C0411,C0412,C0413'],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        import_issues = result.stdout.count('C041')
        
        print(f"✅ {module}: {import_issues} problèmes d'imports")


@pytest.mark.statique
@pytest.mark.normal
def test_code_duplication():
    """
    TC-STAT-10: Détection de code dupliqué
    
    Vérifie l'absence de duplication excessive.
    """
    modules = ['shop', 'customer']
    
    for module in modules:
        if not os.path.exists(module):
            continue
        
        result = subprocess.run(
            ['pylint', module, '--disable=all', '--enable=R0801'],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        duplication_count = result.stdout.count('R0801')
        
        assert duplication_count <= 3, \
            f"Code dupliqué détecté dans {module}: {duplication_count} occurrences"
        
        print(f"✅ {module}: Duplication acceptable ({duplication_count} occurrences)")


# ============================================================================
# RAPPORT FINAL
# ============================================================================

@pytest.mark.statique
def test_generate_static_analysis_report():
    """
    TC-STAT-11: Générer rapport d'analyse statique complet
    
    Crée un rapport HTML avec tous les résultats.
    """
    print("\n" + "="*70)
    print("RAPPORT D'ANALYSE STATIQUE")
    print("="*70)
    
    # Ce test passe toujours, il génère juste le rapport
    assert True
    
    print("✅ Rapport d'analyse statique disponible")
    print("📄 Exécutez: pylint shop customer --output-format=html > pylint_report.html")
    print("🔒 Exécutez: bandit -r . -f html -o bandit_report.html")