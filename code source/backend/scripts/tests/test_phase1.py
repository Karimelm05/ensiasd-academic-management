"""
Quick Test Script for Admin Phase 1

This script performs basic validation checks on the implementation.
"""

import sys
import os

# Add the backend directory to the path
sys.path.insert(0, os.path.dirname(__file__))


def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    
    try:
        from app.controllers.admin import (
            admin_controller,
            academic_session_controller,
            major_controller,
            classroom_controller,
            module_controller,
            element_controller,
            module_element_controller
        )
        print("  ✓ All controllers imported successfully")
        return True
    except ImportError as e:
        print(f"  ✗ Import error: {e}")
        return False


def test_models():
    """Test that models have required fields"""
    print("\nTesting model structure...")
    
    try:
        from app.models import (
            User, Admin, AcademicSession, Major,
            Classroom, Module, Element, ModuleElement
        )
        
        # Check User model
        user_attrs = ['password', 'created_at', 'updated_at']
        for attr in user_attrs:
            assert hasattr(User, attr), f"User missing {attr}"
        print("  ✓ User model has required fields")
        
        # Check AcademicSession model
        session_attrs = ['academic_year', 'start_date', 'end_date', 
                        'created_by_admin_id', 'created_at']
        for attr in session_attrs:
            assert hasattr(AcademicSession, attr), \
                f"AcademicSession missing {attr}"
        print("  ✓ AcademicSession model has required fields")
        
        # Check Major model
        major_attrs = ['description', 'academic_year', 'created_by_admin_id']
        for attr in major_attrs:
            assert hasattr(Major, attr), f"Major missing {attr}"
        print("  ✓ Major model has required fields")
        
        # Check ModuleElement model
        me_attrs = ['priority_level', 'preferred_time_slot']
        for attr in me_attrs:
            assert hasattr(ModuleElement, attr), \
                f"ModuleElement missing {attr}"
        print("  ✓ ModuleElement model has required fields")
        
        return True
    except (ImportError, AssertionError) as e:
        print(f"  ✗ Model test error: {e}")
        return False


def test_routes():
    """Test that routes file is properly configured"""
    print("\nTesting routes configuration...")
    
    try:
        from app.routes.api import api
        
        # Count routes
        route_count = len([r for r in api.url_map._rules if r.endpoint])
        print(f"  ✓ API blueprint has {route_count} routes configured")
        
        return True
    except Exception as e:
        print(f"  ✗ Route test error: {e}")
        return False


def test_controller_functions():
    """Test that controller functions exist"""
    print("\nTesting controller functions...")
    
    try:
        from app.controllers.admin import admin_controller
        
        # Check admin controller functions
        functions = ['admin_login', 'get_admin_dashboard', 'get_admin_by_id']
        for func in functions:
            assert hasattr(admin_controller, func), \
                f"admin_controller missing {func}"
        print("  ✓ Admin controller has required functions")
        
        from app.controllers.admin import academic_session_controller
        
        # Check academic session controller
        functions = ['create_academic_session', 'get_all_academic_sessions']
        for func in functions:
            assert hasattr(academic_session_controller, func), \
                f"academic_session_controller missing {func}"
        print("  ✓ Academic session controller has required functions")
        
        return True
    except (ImportError, AssertionError) as e:
        print(f"  ✗ Controller function test error: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("Phase 1 Implementation Validation")
    print("=" * 60)
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("Models", test_models()))
    results.append(("Routes", test_routes()))
    results.append(("Controllers", test_controller_functions()))
    
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name:.<40} {status}")
    
    total_passed = sum(1 for _, passed in results if passed)
    total_tests = len(results)
    
    print("=" * 60)
    print(f"Total: {total_passed}/{total_tests} tests passed")
    print("=" * 60)
    
    if total_passed == total_tests:
        print("\n✓ All tests passed! Implementation is ready.")
        print("\nNext steps:")
        print("1. Run: flask db migrate -m 'Phase 1 implementation'")
        print("2. Run: flask db upgrade")
        print("3. Run: python seed_admin_data.py")
        print("4. Start server: python run.py")
        return 0
    else:
        print("\n✗ Some tests failed. Please check the errors above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
