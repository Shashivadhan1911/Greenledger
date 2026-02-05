"""
GreenLedger - System Verification Script
Run this to verify all components are properly set up
"""

import os
import sys
from pathlib import Path

def check_file_exists(filepath, description):
    """Check if a file exists"""
    if os.path.exists(filepath):
        print(f"[OK] {description}: {filepath}")
        return True
    else:
        print(f"[MISSING] {description}: {filepath}")
        return False


def main():
    print("=" * 70)
    print("GreenLedger - System Verification")
    print("=" * 70)
    print()
    
    base_dir = Path(__file__).resolve().parent
    all_checks_passed = True
    
    # Check Django apps
    print("Checking Django Apps...")

    apps = ['accounts', 'vendors', 'emissions', 'compliance', 'reports']
    for app in apps:
        app_dir = base_dir / app
        all_checks_passed &= check_file_exists(app_dir / 'models.py', f'{app} models')
        all_checks_passed &= check_file_exists(app_dir / 'views.py', f'{app} views')
        all_checks_passed &= check_file_exists(app_dir / 'admin.py', f'{app} admin')
    print()
    
    # Check core business logic
    print("Checking Business Logic...")
    all_checks_passed &= check_file_exists(
        base_dir / 'emissions' / 'services.py',
        'Emission calculation & variance engine'
    )
    all_checks_passed &= check_file_exists(
        base_dir / 'compliance' / 'scoring.py',
        'Green Tier scoring engine'
    )
    all_checks_passed &= check_file_exists(
        base_dir / 'reports' / 'pdf_generator.py',
        'PDF generation service'
    )
    print()
    
    # Check templates
    print("Checking Templates...")
    templates = [
        'templates/base.html',
        'templates/accounts/login.html',
        'templates/accounts/register.html',
        'templates/vendors/vendor_dashboard.html',
        'templates/vendors/submit_emission.html',
    ]
    for template in templates:
        all_checks_passed &= check_file_exists(base_dir / template, template)
    print()
    
    # Check static files
    print("Checking Static Files...")
    all_checks_passed &= check_file_exists(base_dir / 'static' / 'css' / 'style.css', 'CSS stylesheet')
    all_checks_passed &= check_file_exists(base_dir / 'static' / 'js' / 'main.js', 'JavaScript')
    print()
    
    # Check configuration
    print("Checking Configuration...")
    all_checks_passed &= check_file_exists(base_dir / 'greenledger' / 'settings.py', 'Django settings')
    all_checks_passed &= check_file_exists(base_dir / 'greenledger' / 'urls.py', 'URL configuration')
    all_checks_passed &= check_file_exists(base_dir / 'manage.py', 'Django management script')
    print()
    
    # Check documentation
    print("Checking Documentation...")
    docs = ['README.md', 'QUICKSTART.md', 'DEPLOYMENT.md', 'PROJECT_SUMMARY.md', 'requirements.txt']
    for doc in docs:
        all_checks_passed &= check_file_exists(base_dir / doc, doc)
    print()
    
    # Check migrations
    print("Checking Migrations...")
    migration_dirs = [
        'accounts/migrations',
        'vendors/migrations',
        'emissions/migrations',
        'compliance/migrations',
        'reports/migrations',
    ]
    for migration_dir in migration_dirs:
        migration_path = base_dir / migration_dir / '0001_initial.py'
        if os.path.exists(migration_path):
            print(f"[OK] Migration exists: {migration_dir}")
        else:
            print(f"[WARNING] Migration not found: {migration_dir} (Run: python manage.py makemigrations)")
    print()
    
    # Check management commands
    print("Checking Management Commands...")
    all_checks_passed &= check_file_exists(
        base_dir / 'emissions' / 'management' / 'commands' / 'seed_emission_data.py',
        'Seed data command'
    )
    print()
    
    # Summary
    print("=" * 70)
    if all_checks_passed:
        print("[OK] ALL CHECKS PASSED! GreenLedger is ready!")
        print()
        print("Next Steps:")
        print("1. Configure MySQL credentials in greenledger/settings.py")
        print("2. Run: python manage.py migrate")
        print("3. Run: python manage.py seed_emission_data")
        print("4. Run: python manage.py createsuperuser")
        print("5. Run: python manage.py runserver")
        print("6. Visit: http://localhost:8000")
    else:
        print("[ERROR] SOME CHECKS FAILED! Please review the output above.")
    print("=" * 70)

if __name__ == '__main__':
    main()
