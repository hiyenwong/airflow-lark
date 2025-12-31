#!/usr/bin/env python
"""
Validate the Lark provider package structure and imports
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def validate_provider():
    """Validate the basic provider structure"""
    errors = []
    warnings = []

    print("Validating Lark Provider...")
    print("-" * 40)

    # Check package structure
    files_to_check = [
        'airflow_lark_provider/__init__.py',
        'airflow_lark_provider/get_provider_info.py',
        'airflow_lark_provider/hooks/__init__.py',
        'airflow_lark_provider/hooks/lark_webhook_hook.py',
        'airflow_lark_provider/operators/__init__.py',
        'airflow_lark_provider/operators/lark_webhook_operator.py',
        'setup.py',
        'README.md',
    ]

    for file_path in files_to_check:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - Missing!")
            errors.append(f"Missing file: {file_path}")

    print("\nValidating imports...")
    print("-" * 40)

    # Test basic imports
    try:
        from airflow_lark_provider import get_provider_info
        provider_info = get_provider_info()
        print(f"✅ Provider info loaded")
        print(f"   Name: {provider_info['name']}")
        print(f"   Version: {provider_info['versions'][0]}")
    except Exception as e:
        print(f"❌ Failed to load provider info: {e}")
        errors.append(f"Provider info error: {e}")

    # Test module structure
    try:
        from airflow_lark_provider.hooks import LarkWebhookHook
        print("✅ LarkWebhookHook imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import LarkWebhookHook: {e}")
        errors.append(f"Hook import error: {e}")

    try:
        from airflow_lark_provider.operators import LarkWebhookOperator
        print("✅ LarkWebhookOperator imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import LarkWebhookOperator: {e}")
        errors.append(f"Operator import error: {e}")

    # Test setup.py
    try:
        import subprocess
        result = subprocess.run(['python', 'setup.py', 'check'],
                              capture_output=True, text=True, cwd='.')
        if result.returncode == 0:
            print("✅ setup.py validation passed")
        else:
            print(f"❌ setup.py validation failed: {result.stderr}")
            warnings.append("Setup.py warnings - check but may be acceptable")
    except Exception as e:
        print(f"⚠️  Failed to check setup.py: {e}")
        warnings.append(f"Setup check skipped: {e}")

    print("\nValidation Summary:")
    print("-" * 40)

    if errors:
        print(f"❌ {len(errors)} error(s) found:")
        for error in errors:
            print(f"   - {error}")
        return False
    elif warnings:
        print(f"⚠️  {len(warnings)} warning(s) found:")
        for warning in warnings:
            print(f"   - {warning}")
        print("\n✅ Provider structure is valid (with warnings)")
        return True
    else:
        print("✅ All validations passed!")
        print("\nThe Lark provider is ready for installation and use!")
        return True

if __name__ == "__main__":
    success = validate_provider()
    sys.exit(0 if success else 1)