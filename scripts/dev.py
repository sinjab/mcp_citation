#!/usr/bin/env python3
"""
Development utilities for MCP Citation
Usage: python scripts/dev.py [--test|--type-check|--format|--lint|--all]
"""

import subprocess
import sys


def run_command(cmd, description=None):
    """Run a command and return success status"""
    if description:
        print(f"🔄 {description}...")

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)

    success = result.returncode == 0
    status = "✅" if success else "❌"
    action = description or " ".join(cmd)
    print(f"{status} {action}")

    return success


def run_tests():
    """Run the test suite with coverage"""
    return run_command(
        [
            sys.executable,
            "-m",
            "pytest",
            "--cov=src/mcp_citation",
            "--cov-report=term-missing",
            "--cov-report=html",
            "-v",
        ],
        "Running tests with coverage",
    )


def run_type_check():
    """Run mypy type checking"""
    return run_command([sys.executable, "-m", "mypy", "src/"], "Running type checking")


def format_code():
    """Format code with black and isort"""
    black_success = run_command(
        [sys.executable, "-m", "black", "src/", "tests/", "scripts/"],
        "Formatting code with black",
    )

    isort_success = run_command(
        [sys.executable, "-m", "isort", "src/", "tests/", "scripts/"],
        "Sorting imports with isort",
    )

    return black_success and isort_success


def run_lint():
    """Run ruff linting"""
    return run_command(
        [sys.executable, "-m", "ruff", "check", "src/", "tests/", "scripts/"],
        "Running linting with ruff",
    )


def run_all():
    """Run all checks in sequence"""
    print("🚀 Running all development checks...\n")

    success = True

    # Format first
    success &= format_code()
    print()

    # Then lint
    success &= run_lint()
    print()

    # Type check
    success &= run_type_check()
    print()

    # Finally test
    success &= run_tests()
    print()

    if success:
        print("🎉 All checks passed!")
    else:
        print("💥 Some checks failed!")


def main():
    """Main entry point for development utilities"""
    if len(sys.argv) < 2:
        print("Usage: python scripts/dev.py [--test|--type-check|--format|--lint|--all]")
        sys.exit(1)

    command = sys.argv[1]
    
    if command == "--test":
        success = run_tests()
    elif command == "--type-check":
        success = run_type_check()
    elif command == "--format":
        success = format_code()
    elif command == "--lint":
        success = run_lint()
    elif command == "--all":
        success = run_all()
    else:
        print(f"Unknown command: {command}")
        print("Available commands: --test, --type-check, --format, --lint, --all")
        sys.exit(1)

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
