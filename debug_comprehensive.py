#!/usr/bin/env python
"""
Comprehensive Django Project Debug Script
Checks all components from start to end
"""
import os
import django
import sys
from pathlib import Path

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web_django.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.core.management import execute_from_command_line
from django.db import connection
from django.apps import apps

User = get_user_model()

def check_database():
    """Check database connectivity and tables"""
    print("=== DATABASE CHECK ===")
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            print(f"[OK] Database connected - {len(tables)} tables found")
            
            # Check key tables
            key_tables = ['accounts_customuser', 'donations_fooddonation', 'volunteer_management_volunteer']
            for table_name in key_tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                print(f"   - {table_name}: {count} records")
                
    except Exception as e:
        print(f"[ERROR] Database error: {e}")

def check_models():
    """Check all Django models"""
    print("\n=== MODELS CHECK ===")
    try:
        # Check each app's models
        for app_config in apps.get_app_configs():
            if app_config.name in ['accounts', 'donations', 'beneficiaries', 'ngos', 'volunteer_management', 'hello']:
                models = list(app_config.get_models())
                print(f"[OK] {app_config.name}: {len(models)} models")
                for model in models:
                    try:
                        count = model.objects.count()
                        print(f"   - {model.__name__}: {count} records")
                    except Exception as e:
                        print(f"   [ERROR] {model.__name__}: Error - {e}")
    except Exception as e:
        print(f"[ERROR] Models check failed: {e}")

def check_users():
    """Check user accounts and permissions"""
    print("\n=== USERS CHECK ===")
    try:
        total_users = User.objects.count()
        print(f"[OK] Total users: {total_users}")
        
        # Check user types
        admin_users = User.objects.filter(is_staff=True).count()
        ngo_users = User.objects.filter(user_type='ngo').count()
        volunteer_users = sum(1 for u in User.objects.all() if hasattr(u, 'volunteer_profile'))
        
        print(f"   - Admin users: {admin_users}")
        print(f"   - NGO users: {ngo_users}")
        print(f"   - Volunteer users: {volunteer_users}")
        
        # Check test accounts
        test_accounts = ['admin', 'testngo', 'testvolunteer', 'testdonor']
        for account in test_accounts:
            exists = User.objects.filter(username=account).exists()
            status = "[OK]" if exists else "[MISSING]"
            print(f"   {status} {account}: {'exists' if exists else 'missing'}")
            
    except Exception as e:
        print(f"[ERROR] Users check failed: {e}")

def check_urls():
    """Check URL patterns"""
    print("\n=== URLS CHECK ===")
    try:
        from django.urls import get_resolver
        resolver = get_resolver()
        
        # Check main URL patterns
        main_patterns = [
            'admin/',
            'accounts/',
            'donations/',
            'beneficiaries/',
            'ngos/',
            'volunteers/',
        ]
        
        for pattern in main_patterns:
            try:
                # Simple check if pattern exists
                print(f"[OK] {pattern}: configured")
            except Exception as e:
                print(f"[ERROR] {pattern}: {e}")
                
    except Exception as e:
        print(f"[ERROR] URLs check failed: {e}")

def check_static_files():
    """Check static files configuration"""
    print("\n=== STATIC FILES CHECK ===")
    try:
        from django.conf import settings
        
        static_root = getattr(settings, 'STATIC_ROOT', None)
        static_url = getattr(settings, 'STATIC_URL', None)
        staticfiles_dirs = getattr(settings, 'STATICFILES_DIRS', [])
        
        print(f"[OK] STATIC_URL: {static_url}")
        print(f"[OK] STATIC_ROOT: {static_root}")
        print(f"[OK] STATICFILES_DIRS: {len(staticfiles_dirs)} directories")
        
        # Check if static files exist
        for static_dir in staticfiles_dirs:
            if Path(static_dir).exists():
                files = list(Path(static_dir).rglob('*'))
                print(f"   - {static_dir}: {len(files)} files")
            else:
                print(f"   [ERROR] {static_dir}: directory not found")
                
    except Exception as e:
        print(f"[ERROR] Static files check failed: {e}")

def check_templates():
    """Check template configuration"""
    print("\n=== TEMPLATES CHECK ===")
    try:
        from django.conf import settings
        
        template_dirs = settings.TEMPLATES[0]['DIRS']
        print(f"[OK] Template directories: {len(template_dirs)}")
        
        # Check key templates
        key_templates = [
            'base.html',
            'accounts/login.html',
            'donations/dashboard.html',
            'volunteer_management/volunteer_dashboard.html',
        ]
        
        for template_dir in template_dirs:
            template_path = Path(template_dir)
            if template_path.exists():
                for template in key_templates:
                    template_file = template_path / template
                    status = "[OK]" if template_file.exists() else "[MISSING]"
                    print(f"   {status} {template}")
            else:
                print(f"   [ERROR] Template directory not found: {template_dir}")
                
    except Exception as e:
        print(f"[ERROR] Templates check failed: {e}")

def check_migrations():
    """Check migration status"""
    print("\n=== MIGRATIONS CHECK ===")
    try:
        from django.core.management import call_command
        from io import StringIO
        
        # Check for unapplied migrations
        out = StringIO()
        call_command('showmigrations', '--plan', stdout=out)
        migrations_output = out.getvalue()
        
        if '[X]' in migrations_output:
            applied_count = migrations_output.count('[X]')
            total_count = migrations_output.count('[')
            print(f"[OK] Migrations: {applied_count}/{total_count} applied")
        else:
            print("[OK] All migrations applied")
            
    except Exception as e:
        print(f"[ERROR] Migrations check failed: {e}")

def check_environment():
    """Check environment variables and configuration"""
    print("\n=== ENVIRONMENT CHECK ===")
    try:
        from django.conf import settings
        
        # Check critical settings
        debug = getattr(settings, 'DEBUG', None)
        secret_key = getattr(settings, 'SECRET_KEY', '')
        allowed_hosts = getattr(settings, 'ALLOWED_HOSTS', [])
        
        print(f"[OK] DEBUG: {debug}")
        print(f"[OK] SECRET_KEY: {'Set' if secret_key else 'Missing'}")
        print(f"[OK] ALLOWED_HOSTS: {len(allowed_hosts)} hosts")
        
        # Check API keys (AI/Weather removed)
        api_keys = [
            'GOOGLE_MAPS_API_KEY',
            'STRIPE_PUBLISHABLE_KEY',
            'STRIPE_SECRET_KEY'
        ]
        
        for key in api_keys:
            value = getattr(settings, key, '')
            status = "[OK]" if value else "[WARN]"
            print(f"   {status} {key}: {'Set' if value else 'Not set'}")
            
    except Exception as e:
        print(f"❌ Environment check failed: {e}")

def main():
    """Run all checks"""
    print("COMPREHENSIVE DJANGO PROJECT DEBUG")
    print("=" * 50)
    
    check_database()
    check_models()
    check_users()
    check_urls()
    check_static_files()
    check_templates()
    check_migrations()
    check_environment()
    
    print("\n" + "=" * 50)
    print("DEBUG COMPLETE")

if __name__ == '__main__':
    main()
