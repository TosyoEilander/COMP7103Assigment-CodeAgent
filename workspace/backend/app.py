from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import os

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

@app.route('/')
def index():
    """服务前端首页"""
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """服务其他静态文件"""
    return send_from_directory(app.static_folder, path)

@app.route('/api/papers', methods=['GET'])
def get_papers():
    try:
        category = request.args.get('category', 'all')
        limit = int(request.args.get('limit', 20))
        
        # 将'cs'映射为'all'
        if category == 'cs':
            category = 'all'
        
        from arxiv_client import ArxivClient
        client = ArxivClient()
        
        # 获取真实最新论文
        papers = client.get_daily_papers(category=category, limit=limit)
        
        # 格式化数据以匹配前端需求
        formatted_papers = []
        for paper in papers:
            formatted_papers.append({
                'id': paper.get('id'),
                'title': paper.get('title'),
                'authors': paper.get('authors', []),
                'abstract': paper.get('abstract'),
                'categories': paper.get('categories', []),
                'primary_category': paper.get('categories', [''])[0] if paper.get('categories') else '',
                'published': paper.get('published_date'),
                'pdf_url': paper.get('pdf_url')
            })
        
        return jsonify({
            "success": True,
            "data": {
                "papers": formatted_papers,
                "total": len(formatted_papers),
                "category": category
            }
        })
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/papers/<paper_id>', methods=['GET'])
def get_paper_detail(paper_id):
    """获取论文详情"""
    try:
        from arxiv_client import ArxivClient
        client = ArxivClient()
        
        paper = client.get_paper_by_id(paper_id)
        
        if not paper:
            return jsonify({"success": False, "error": "论文未找到"}), 404
        
        # 生成引用格式
        authors_str = ' and '.join(paper.get('authors', []))
        year = paper.get('published_date', '')[:4] if paper.get('published_date') else '2024'
        
        bibtex = f"""@article{{{paper_id},
  title={{{paper.get('title')}}},
  author={{{authors_str}}},
  journal={{arXiv preprint}},
  year={{{year}}},
  eprint={{{paper_id}}}
}}"""
        
        citation = f"{', '.join(paper.get('authors', []))}. \"{paper.get('title')}\". arXiv preprint {paper_id} ({year})."
        
        return jsonify({
            "success": True,
            "data": {
                **paper,
                'bibtex': bibtex,
                'citation': citation
            }
        })
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """获取CS分类列表API"""
    from arxiv_client import ArxivClient
    client = ArxivClient()
    
    categories_dict = client.get_categories()
    categories = [{"code": code, "name": code} for code in categories_dict.keys()]
    
    return jsonify({
        "success": True,
        "data": categories
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)