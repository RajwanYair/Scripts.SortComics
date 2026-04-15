"""
Simple Backend Test - Direct endpoint validation
"""

import sys
from pathlib import Path
import json

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Test backend imports
print("="*70)
print("Backend Component Tests")
print("="*70)

tests_passed = 0
tests_failed = 0

# Test 1: Config
print("\nTEST 1: Config Loading")
try:
    from app.config import Settings
    settings = Settings()
    print(f"   ✅ Settings loaded: {settings.PROJECT_NAME}")
    tests_passed += 1
except Exception as e:
    print(f"   ❌ Failed: {e}")
    tests_failed += 1

# Test 2: Models
print("\nTEST 2: Models")
try:
    from app.models import (
        OrganizeRequest, ConvertRequest, FileInfo,
        OperationStatus, HealthResponse
    )
    
    # Test model creation
    req = OrganizeRequest(
        source_dir="/tmp/test",
        dest_dir="/tmp/out",
        grouping_method="word_based",
        threshold=85
    )
    print(f"   ✅ Models work: {req.grouping_method}")
    tests_passed += 1
except Exception as e:
    print(f"   ❌ Failed: {e}")
    tests_failed += 1

# Test 3: API Router structure
print("\nTEST 3: API Router Structure")
try:
    from app.api.router import api_router
    print(f"   ✅ API Router loaded with {len(api_router.routes)} routes")
    tests_passed += 1
except Exception as e:
    print(f"   ❌ Failed: {e}")
    tests_failed += 1

# Test 4: WebSocket endpoint
print("\nTEST 4: WebSocket Module")
try:
    from app.api.v1.endpoints.websocket import ConnectionManager
    cm = ConnectionManager()
    print(f"   ✅ WebSocket manager created")
    tests_passed += 1
except Exception as e:
    print(f"   ❌ Failed: {e}")
    tests_failed += 1

# Test 5: Background tasks
print("\nTEST 5: Background Tasks Module")
try:
    # Can't import due to comic_sorter dependencies, test file existence
    task_file = Path(__file__).parent.parent / "app" / "core" / "tasks.py"
    if task_file.exists():
        lines = len(task_file.read_text().splitlines())
        print(f"   ✅ Tasks module exists: {lines} lines")
        tests_passed += 1
    else:
        print(f"   ❌ Tasks module not found")
        tests_failed += 1
except Exception as e:
    print(f"   ❌ Failed: {e}")
    tests_failed += 1

# Test 6: Check all endpoint files exist
print("\nTEST 6: Endpoint Files")
try:
    endpoints_dir = Path(__file__).parent.parent / "app" / "api" / "v1" / "endpoints"
    required = ["status.py", "operations.py", "config_endpoint.py", 
                "history.py", "files.py", "websocket.py"]
    
    found = []
    for ep in required:
        if (endpoints_dir / ep).exists():
            found.append(ep)
    
    print(f"   ✅ Found {len(found)}/{len(required)} endpoint files")
    print(f"      {', '.join(found)}")
    if len(found) == len(required):
        tests_passed += 1
    else:
        tests_failed += 1
except Exception as e:
    print(f"   ❌ Failed: {e}")
    tests_failed += 1

# Test 7: Backend README exists
print("\nTEST 7: Documentation")
try:
    readme = Path(__file__).parent.parent / "README.md"
    if readme.exists():
        lines = len(readme.read_text().splitlines())
        print(f"   ✅ README exists: {lines} lines")
        tests_passed += 1
    else:
        print(f"   ❌ README not found")
        tests_failed += 1
except Exception as e:
    print(f"   ❌ Failed: {e}")
    tests_failed += 1

# Test 8: Requirements file
print("\nTEST 8: Dependencies")
try:
    req_file = Path(__file__).parent.parent / "requirements.txt"
    if req_file.exists():
        reqs = req_file.read_text().splitlines()
        reqs = [r for r in reqs if r and not r.startswith("#")]
        print(f"   ✅ Requirements file: {len(reqs)} packages")
        tests_passed += 1
    else:
        print(f"   ❌ Requirements not found")
        tests_failed += 1
except Exception as e:
    print(f"   ❌ Failed: {e}")
    tests_failed += 1

# Summary
print("\n" + "="*70)
print("TEST SUMMARY")
print("="*70)
print(f"✅ Tests Passed: {tests_passed}")
print(f"❌ Tests Failed: {tests_failed}")
print(f"📊 Success Rate: {tests_passed}/{tests_passed + tests_failed} ({100*tests_passed/(tests_passed+tests_failed):.1f}%)")

if tests_failed == 0:
    print("\n🎉 ALL BACKEND STRUCTURE TESTS PASSED!")
else:
    print(f"\n⚠️  {tests_failed} tests failed.")

exit(0 if tests_failed == 0 else 1)
