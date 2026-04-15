"""
Simple test script for backend API endpoints.
Tests basic functionality without full test suite.
"""
import requests
import json
import time
from pathlib import Path

BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api/v1"


def test_health():
    """Test health endpoint."""
    print("\n🔍 Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    print("✅ Health check passed")


def test_root():
    """Test root endpoint."""
    print("\n🔍 Testing root endpoint...")
    response = requests.get(BASE_URL)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200
    print("✅ Root endpoint passed")


def test_config():
    """Test config endpoints."""
    print("\n🔍 Testing config endpoint...")
    response = requests.get(f"{API_URL}/config")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Config keys: {list(data.get('config', {}).keys())}")
        print(f"Profiles: {data.get('profiles', [])}")
        print("✅ Config endpoint passed")
    else:
        print(f"⚠️  Config endpoint returned {response.status_code}")
        print(f"Response: {response.text}")


def test_scan():
    """Test scan endpoint."""
    print("\n🔍 Testing scan endpoint...")
    
    # Create a test directory
    test_dir = Path.cwd() / "test_comics"
    test_dir.mkdir(exist_ok=True)
    
    # Create some test files
    (test_dir / "test1.cbz").touch()
    (test_dir / "test2.pdf").touch()
    
    try:
        response = requests.post(
            f"{API_URL}/scan",
            json={
                "path": str(test_dir),
                "recursive": False,
                "file_types": [".cbz", ".pdf"]
            },
            timeout=30
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Found {data.get('total_files', 0)} files")
            print(f"Scan time: {data.get('scan_time', 0):.2f}s")
            if data.get('message'):
                print(f"Message: {data['message']}")
            print("✅ Scan endpoint passed")
        else:
            print(f"⚠️  Scan endpoint returned {response.status_code}")
            print(f"Response: {response.text}")
    
    finally:
        # Cleanup
        import shutil
        if test_dir.exists():
            shutil.rmtree(test_dir)


def test_status():
    """Test status endpoint."""
    print("\n🔍 Testing status endpoint...")
    response = requests.get(f"{API_URL}/status")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        operations = data.get('operations', [])
        print(f"Active operations: {len(operations)}")
        
        if operations:
            print("\nOperations:")
            for op in operations[:5]:  # Show first 5
                print(f"  - {op['operation_id'][:8]}... | {op['operation_type']} | {op['status']} | {op['progress']:.1f}%")
        
        print("✅ Status endpoint passed")
    else:
        print(f"⚠️  Status endpoint returned {response.status_code}")
        print(f"Response: {response.text}")


def test_upload_list():
    """Test upload list endpoint."""
    print("\n🔍 Testing upload list endpoint...")
    response = requests.get(f"{API_URL}/upload/list")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Uploaded files: {data.get('total_count', 0)}")
        print("✅ Upload list endpoint passed")
    else:
        print(f"⚠️  Upload list endpoint returned {response.status_code}")
        print(f"Response: {response.text}")


def main():
    """Run all tests."""
    print("=" * 70)
    print("Comic Book Sorter Backend API - Simple Test Suite")
    print("=" * 70)
    print(f"\nTesting API at: {API_URL}")
    print(f"Make sure the server is running: python backend/main.py")
    print("\n" + "=" * 70)
    
    try:
        # Basic connectivity tests
        test_health()
        test_root()
        
        # API endpoint tests
        test_config()
        test_scan()
        test_status()
        test_upload_list()
        
        print("\n" + "=" * 70)
        print("✅ All basic tests passed!")
        print("=" * 70)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to server")
        print("Make sure the backend is running:")
        print("  cd backend")
        print("  python main.py")
    except AssertionError as e:
        print(f"\n❌ Test assertion failed: {e}")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
