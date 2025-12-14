#!/usr/bin/env python3
"""
启动Flask应用的脚本
"""
import os
import sys

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app

if __name__ == '__main__':
    print("🚀 Starting arXiv CS Daily API Server...")
    print("📚 Available endpoints:")
    print("   - GET /              - API信息")
    print("   - GET /api/papers     - 论文列表")
    print("   - GET /api/papers/<id> - 论文详情")
    print("   - GET /api/categories - 分类列表")
    print("\n🌐 Server running at: http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    
    app.run(debug=True, host='0.0.0.0', port=5000)