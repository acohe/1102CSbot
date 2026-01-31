"""Test script to verify Phase 1 setup."""

import sys
from pathlib import Path

# Color output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"
BOLD = "\033[1m"


def print_status(message, status="info"):
    """Print colored status message."""
    if status == "success":
        print(f"{GREEN}✓{RESET} {message}")
    elif status == "error":
        print(f"{RED}✗{RESET} {message}")
    elif status == "warning":
        print(f"{YELLOW}⚠{RESET} {message}")
    else:
        print(f"  {message}")


def test_imports():
    """Test Python package imports."""
    print(f"\n{BOLD}Testing Python Imports...{RESET}")

    packages = [
        ("fastapi", "FastAPI"),
        ("anthropic", "Anthropic"),
        ("pinecone", "Pinecone"),
        ("sqlalchemy", "SQLAlchemy"),
        ("pymongo", "PyMongo"),
        ("redis", "Redis"),
        ("docx", "python-docx"),
        ("fitz", "PyMuPDF"),
        ("openpyxl", "openpyxl"),
        ("pptx", "python-pptx"),
        ("sentence_transformers", "sentence-transformers"),
    ]

    all_success = True
    for package, name in packages:
        try:
            __import__(package)
            print_status(f"{name} installed", "success")
        except ImportError:
            print_status(f"{name} NOT installed", "error")
            all_success = False

    return all_success


def test_env_file():
    """Check if .env file exists."""
    print(f"\n{BOLD}Checking Configuration...{RESET}")

    env_file = Path(__file__).parent.parent / ".env"
    env_example = Path(__file__).parent.parent / ".env.example"

    if env_file.exists():
        print_status(".env file exists", "success")

        # Check for critical variables
        with open(env_file) as f:
            content = f.read()

        critical_vars = [
            "ANTHROPIC_API_KEY",
            "PINECONE_API_KEY",
            "DATABASE_URL",
            "MONGODB_URI",
        ]

        for var in critical_vars:
            if var in content and not f"{var}=your-" in content:
                print_status(f"  {var} configured", "success")
            else:
                print_status(f"  {var} needs configuration", "warning")

        return True
    else:
        print_status(".env file NOT found", "error")
        if env_example.exists():
            print_status("Run: cp .env.example .env", "warning")
        return False


def test_directories():
    """Check if required directories exist."""
    print(f"\n{BOLD}Checking Directory Structure...{RESET}")

    base_dir = Path(__file__).parent.parent
    required_dirs = [
        "backend/src/api",
        "backend/src/knowledge",
        "backend/src/database",
        "backend/src/models",
        "backend/src/utils",
        "data/raw",
        "data/processed",
        "data/templates",
        "scripts",
        "docs",
    ]

    all_exist = True
    for dir_path in required_dirs:
        full_path = base_dir / dir_path
        if full_path.exists():
            print_status(f"{dir_path}/", "success")
        else:
            print_status(f"{dir_path}/ NOT found", "error")
            all_exist = False

    return all_exist


def test_source_documents():
    """Check if source documents are accessible."""
    print(f"\n{BOLD}Checking Source Documents...{RESET}")

    source_dir = Path("/Users/AKCohen/Library/CloudStorage/Dropbox/1) Active Projects/Project Anvil/TEST_SITE/BIA/")

    if source_dir.exists():
        file_count = len(list(source_dir.rglob("*.*")))
        print_status(f"Source directory accessible", "success")
        print_status(f"  {file_count} files found", "info")
        return True
    else:
        print_status("Source directory NOT accessible", "error")
        print_status(f"  Expected: {source_dir}", "info")
        return False


def test_anthropic_connection():
    """Test Anthropic API connection."""
    print(f"\n{BOLD}Testing Anthropic API...{RESET}")

    try:
        # Add both backend and parent directory to path
        backend_path = Path(__file__).parent.parent / "backend"
        sys.path.insert(0, str(backend_path))
        sys.path.insert(0, str(backend_path.parent))

        from config.development import settings

        if not settings.ANTHROPIC_API_KEY or settings.ANTHROPIC_API_KEY.startswith("sk-ant-your"):
            print_status("Anthropic API key not configured", "warning")
            return False

        from anthropic import Anthropic

        client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)

        # Test with a simple request
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=50,
            messages=[{"role": "user", "content": "Say 'API test successful' and nothing else."}],
        )

        if "successful" in response.content[0].text.lower():
            print_status("Anthropic API connection working", "success")
            return True
        else:
            print_status("Anthropic API returned unexpected response", "warning")
            return False

    except Exception as e:
        print_status(f"Anthropic API test failed: {str(e)}", "error")
        return False


def test_pinecone_connection():
    """Test Pinecone connection."""
    print(f"\n{BOLD}Testing Pinecone...{RESET}")

    try:
        # Add both backend and parent directory to path
        backend_path = Path(__file__).parent.parent / "backend"
        sys.path.insert(0, str(backend_path))
        sys.path.insert(0, str(backend_path.parent))

        from config.development import settings

        if not settings.PINECONE_API_KEY or settings.PINECONE_API_KEY.startswith("your-"):
            print_status("Pinecone API key not configured", "warning")
            return False

        from pinecone import Pinecone

        pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        indexes = pc.list_indexes()

        print_status("Pinecone connection working", "success")
        print_status(f"  {len(indexes)} indexes found", "info")

        return True

    except Exception as e:
        print_status(f"Pinecone test failed: {str(e)}", "error")
        return False


def main():
    """Run all tests."""
    print(f"\n{BOLD}{'=' * 60}{RESET}")
    print(f"{BOLD}BIA Acquisition Agent - Setup Verification{RESET}")
    print(f"{BOLD}{'=' * 60}{RESET}")

    results = {
        "imports": test_imports(),
        "env": test_env_file(),
        "directories": test_directories(),
        "source_docs": test_source_documents(),
        "anthropic": test_anthropic_connection(),
        "pinecone": test_pinecone_connection(),
    }

    # Summary
    print(f"\n{BOLD}{'=' * 60}{RESET}")
    print(f"{BOLD}Summary{RESET}")
    print(f"{BOLD}{'=' * 60}{RESET}\n")

    passed = sum(results.values())
    total = len(results)

    for test_name, result in results.items():
        status = "success" if result else "error"
        print_status(f"{test_name.replace('_', ' ').title()}: {'PASS' if result else 'FAIL'}", status)

    print(f"\n{BOLD}Overall: {passed}/{total} tests passed{RESET}\n")

    if passed == total:
        print(f"{GREEN}{BOLD}✓ System ready for document ingestion!{RESET}\n")
        print("Next steps:")
        print("  1. cd scripts")
        print("  2. python ingest_documents.py --limit 10  # Test with 10 files")
        print("  3. python ingest_documents.py             # Full ingestion")
        return 0
    else:
        print(f"{RED}{BOLD}✗ Please fix configuration issues before proceeding{RESET}\n")
        print("See docs/GETTING_STARTED.md for setup instructions")
        return 1


if __name__ == "__main__":
    sys.exit(main())
