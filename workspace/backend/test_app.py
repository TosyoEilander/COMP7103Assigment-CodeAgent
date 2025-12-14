#!/usr/bin/env python3
"""
测试Flask应用的简单脚本
"""
import requests
import json

BASE_URL = "http://localhost:5000"

def test_home():
    """测试主页"""
    response = requests.get(f"{BASE_URL}/")
    print("Home endpoint:")
    print(json.dumps(response.json(), indent=2))
    print()

def test_papers():
    """测试论文列表API"""
    # 测试获取所有论文
    response = requests.get(f"{BASE_URL}/api/papers")
    print("All papers:")
    print(json.dumps(response.json(), indent=2))
    print()
    
    # 测试按分类过滤
    response = requests.get(f"{BASE_URL}/api/papers?category=cs.CV")
    print("CS.CV papers:")
    print(json.dumps(response.json(), indent=2))
    print()

def test_paper_detail():
    """测试论文详情API"""
    response = requests.get(f"{BASE_URL}/api/papers/2401.00001")
    print("Paper detail:")
    print(json.dumps(response.json(), indent=2))
    print()

def test_categories():
    """测试分类列表API"""
    response = requests.get(f"{BASE_URL}/api/categories")
    print("Categories:")
    print(json.dumps(response.json(), indent=2))
    print()

if __name__ == "__main__":
    print("Testing arXiv CS Daily API...")
    print("=" * 50)
    
    try:
        test_home()
        test_papers()
        test_paper_detail()
        test_categories()
        print("✅ All tests completed successfully!")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Please make sure Flask app is running:")
        print("   python backend/app.py")
    except Exception as e:
        print(f"❌ Error during testing: {e}")