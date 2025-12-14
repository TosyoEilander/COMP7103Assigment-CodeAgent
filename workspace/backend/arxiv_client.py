"""
arXiv API客户端
用于获取真实的CS领域论文数据，支持分类查询
"""

import requests
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import List, Dict, Optional
import time


class ArxivClient:
    """arXiv API客户端类"""
    
    def __init__(self):
        self.base_url = "https://export.arxiv.org/api/query"
        self.namespace = {
            'atom': 'http://www.w3.org/2005/Atom',
            'arxiv': 'http://arxiv.org/schemas/atom'
        }
        
        # CS领域分类映射
        self.cs_categories = {
            'all': 'cat:cs.*',
            'ai': 'cat:cs.AI',
            'cv': 'cat:cs.CV',
            'nlp': 'cat:cs.CL',
            'ml': 'cat:cs.LG',
            'systems': 'cat:cs.SY',
            'security': 'cat:cs.CR',
            'networks': 'cat:cs.NI',
            'db': 'cat:cs.DB',
            'se': 'cat:cs.SE',
            'theory': 'cat:cs.CC',
            'robotics': 'cat:cs.RO',
            'graphics': 'cat:cs.GR',
            'hci': 'cat:cs.HC'
        }
    
    def get_categories(self) -> Dict[str, str]:
        """获取可用的CS分类"""
        return self.cs_categories
    
    def search_papers(self, 
                     category: str = 'all', 
                     max_results: int = 10,
                     start_index: int = 0,
                     sort_by: str = 'submittedDate') -> List[Dict]:
        """搜索论文"""
        try:
            # 构建查询参数
            search_query = self.cs_categories.get(category, 'cat:cs.*')
            
            params = {
                'search_query': search_query,
                'start': start_index,
                'max_results': max_results,
                'sortBy': sort_by,
                'sortOrder': 'descending'
            }
            
            print(f"📡 Fetching papers from arXiv: {search_query}, max_results={max_results}")
            
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            papers = self._parse_response(response.text)
            print(f"✅ Successfully fetched {len(papers)} papers")
            return papers
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Request error: {e}")
            return []
        except ET.ParseError as e:
            print(f"❌ XML Parse error: {e}")
            return []
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return []
    
    def get_paper_by_id(self, paper_id: str) -> Optional[Dict]:
        """根据ID获取单篇论文详情"""
        try:
            params = {
                'id_list': paper_id
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            papers = self._parse_response(response.text)
            return papers[0] if papers else None
            
        except Exception as e:
            print(f"❌ Error fetching paper {paper_id}: {e}")
            return None
    
    def _parse_response(self, xml_content: str) -> List[Dict]:
        """解析arXiv API的XML响应"""
        papers = []
        
        try:
            root = ET.fromstring(xml_content)
            
            # 查找所有entry元素
            for entry in root.findall('{http://www.w3.org/2005/Atom}entry'):
                paper = self._parse_paper_entry(entry)
                if paper:
                    papers.append(paper)
                    
            return papers
            
        except ET.ParseError as e:
            print(f"❌ XML parsing error: {e}")
            return []
    
    def _parse_paper_entry(self, entry) -> Optional[Dict]:
        """解析单个论文条目"""
        try:
            # 提取ID
            id_elem = entry.find('{http://www.w3.org/2005/Atom}id')
            arxiv_id = id_elem.text.split('/abs/')[-1] if id_elem is not None else ''
            
            # 提取标题
            title_elem = entry.find('{http://www.w3.org/2005/Atom}title')
            title = title_elem.text.strip().replace('\n', ' ') if title_elem is not None else ''
            
            # 提取摘要
            summary_elem = entry.find('{http://www.w3.org/2005/Atom}summary')
            abstract = summary_elem.text.strip().replace('\n', ' ') if summary_elem is not None else ''
            
            # 提取作者
            authors = []
            for author in entry.findall('{http://www.w3.org/2005/Atom}author'):
                name_elem = author.find('{http://www.w3.org/2005/Atom}name')
                if name_elem is not None:
                    authors.append(name_elem.text)
            
            # 提取发布日期
            published_elem = entry.find('{http://www.w3.org/2005/Atom}published')
            published_date = published_elem.text[:10] if published_elem is not None else ''
            
            # 提取分类
            categories = []
            for category in entry.findall('{http://www.w3.org/2005/Atom}category'):
                term = category.get('term')
                if term:
                    categories.append(term)
            
            # PDF链接
            pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
            
            return {
                'id': arxiv_id,
                'title': title,
                'abstract': abstract,
                'authors': authors,
                'published_date': published_date,
                'categories': categories,
                'pdf_url': pdf_url
            }
            
        except Exception as e:
            print(f"❌ Error parsing paper entry: {e}")
            return None
    
    def get_daily_papers(self, category: str = 'all', limit: int = 20) -> List[Dict]:
        """获取每日论文"""
        return self.search_papers(category=category, max_results=limit, sort_by='submittedDate')
    
    def get_trending_papers(self, category: str = 'all', limit: int = 20) -> List[Dict]:
        """获取热门论文"""
        return self.search_papers(category=category, max_results=limit, sort_by='relevance')


# 创建全局客户端实例
arxiv_client = ArxivClient()


# 测试函数
def test_arxiv_client():
    """测试arXiv客户端功能"""
    client = ArxivClient()
    
    print("=== 测试arXiv客户端 ===\n")
    
    # 测试获取分类
    categories = client.get_categories()
    print(f"可用分类: {list(categories.keys())}\n")
    
    # 测试搜索AI论文
    print("=== 搜索AI论文 ===")
    ai_papers = client.search_papers(category='ai', max_results=3)
    for i, paper in enumerate(ai_papers, 1):
        print(f"{i}. {paper['title']}")
        print(f"   作者: {', '.join(paper['authors'][:3])}")
        print(f"   分类: {paper['categories']}")
        print()
    
    # 测试获取单篇论文
    if ai_papers:
        print("=== 获取单篇论文详情 ===")
        paper_id = ai_papers[0]['id']
        paper_detail = client.get_paper_by_id(paper_id)
        if paper_detail:
            print(f"标题: {paper_detail['title']}")
            print(f"作者: {', '.join(paper_detail['authors'])}")
            print(f"摘要预览: {paper_detail['abstract'][:200]}...")
            print(f"PDF链接: {paper_detail['pdf_url']}")


if __name__ == "__main__":
    test_arxiv_client()