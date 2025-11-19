#!/usr/bin/env python3
"""
Quick verification script for NewsDetector setup
"""

import os
import subprocess
import sys


def check_file_exists(filepath: str, description: str) -> bool:
    """Check if file exists"""
    exists = os.path.exists(filepath)
    print(f"{'✅' if exists else '❌'} {description}: {filepath}")
    return exists


def check_directory_structure():
    """Check project directory structure"""
    print("📁 Checking directory structure...")

    checks = [
        ("backend/", "Backend directory"),
        ("frontend/", "Frontend directory"),
        ("docker-compose.yml", "Docker Compose file"),
        ("README.md", "README file"),
        (".env.example", "Environment template"),
        ("tests/", "Tests directory"),
        ("scripts/", "Scripts directory"),
    ]

    for path, desc in checks:
        check_file_exists(path, desc)


def check_backend_structure():
    """Check backend structure"""
    print("\n🔧 Checking backend structure...")

    backend_checks = [
        ("backend/app/main.py", "Main FastAPI app"),
        ("backend/requirements.txt", "Python dependencies"),
        ("backend/Dockerfile", "Backend Dockerfile"),
        ("backend/app/core/config.py", "Configuration"),
        ("backend/app/models/", "Database models"),
        ("backend/app/api/v1/", "API endpoints"),
        ("backend/app/services/", "Service modules"),
    ]

    for path, desc in backend_checks:
        check_file_exists(path, desc)


def check_frontend_structure():
    """Check frontend structure"""
    print("\n🎨 Checking frontend structure...")

    frontend_checks = [
        ("frontend/package.json", "Package configuration"),
        ("frontend/src/app/", "Next.js app directory"),
        ("frontend/src/components/", "React components"),
        ("frontend/src/lib/", "Utility libraries"),
        ("frontend/src/store/", "State management"),
        ("frontend/Dockerfile", "Frontend Dockerfile"),
        ("frontend/next.config.js", "Next.js configuration"),
    ]

    for path, desc in frontend_checks:
        check_file_exists(path, desc)


def check_configuration_files():
    """Check configuration files"""
    print("\n⚙️ Checking configuration files...")

    config_checks = [
        ("backend/.env.example", "Backend env template"),
        ("frontend/tailwind.config.js", "TailwindCSS config"),
        ("frontend/tsconfig.json", "TypeScript config"),
        (".env.example", "Root env template"),
    ]

    for path, desc in config_checks:
        check_file_exists(path, desc)


def check_docker_files():
    """Check Docker configuration"""
    print("\n🐳 Checking Docker configuration...")

    docker_checks = [
        ("docker-compose.yml", "Docker Compose configuration"),
        ("backend/Dockerfile", "Backend Dockerfile"),
        ("frontend/Dockerfile", "Frontend Dockerfile"),
    ]

    for path, desc in docker_checks:
        check_file_exists(path, desc)


def check_documentation():
    """Check documentation"""
    print("\n📚 Checking documentation...")

    doc_checks = [
        ("README.md", "Main README"),
        ("claude.md", "Project requirements"),
        (".env.example", "Environment documentation"),
    ]

    for path, desc in doc_checks:
        check_file_exists(path, desc)


def main():
    """Main verification function"""
    print("🚀 NewsDetector Setup Verification")
    print("=" * 50)

    check_directory_structure()
    check_backend_structure()
    check_frontend_structure()
    check_configuration_files()
    check_docker_files()
    check_documentation()

    print("\n" + "=" * 50)
    print("✅ Setup verification completed!")
    print("\nNext steps:")
    print("1. Copy .env.example to .env and configure your settings")
    print("2. Run: docker-compose up --build")
    print("3. Visit: http://localhost:3000 (frontend)")
    print("4. Visit: http://localhost:8000/docs (API documentation)")
    print("\nFor testing, run:")
    print("- python scripts/deploy_check.py")
    print("- python -m pytest tests/")


if __name__ == "__main__":
    main()