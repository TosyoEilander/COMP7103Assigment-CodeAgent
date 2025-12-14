/**
 * 后端API调用服务封装
 * 处理论文列表和详情数据获取
 */
class ApiService {
    static BASE_URL = 'http://127.0.0.1:5000/api';

    /**
     * 获取论文列表
     * @param {string} category - 论文分类
     * @param {number} page - 页码
     * @param {number} limit - 每页数量
     * @returns {Promise<Array>} 论文列表
     */
    static async getPapers(category = '', page = 1, limit = 10) {
        try {
            const params = new URLSearchParams({
                category: category,
                limit: limit.toString()
            });

            const response = await fetch(`${this.BASE_URL}/papers?${params}`);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const result = await response.json();
            
            if (!result.success) {
                throw new Error(result.error || '获取论文列表失败');
            }

            return result.data.papers || [];
        } catch (error) {
            console.error('获取论文列表失败:', error);
            
            // 如果后端服务不可用，返回模拟数据
            if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
                console.warn('后端服务不可用，返回模拟数据');
                return this.getMockPapers(category, limit);
            }
            
            throw error;
        }
    }

    /**
     * 获取论文详情
     * @param {string} paperId - 论文ID
     * @returns {Promise<Object>} 论文详情
     */
    static async getPaperDetail(paperId) {
        try {
            const response = await fetch(`${this.BASE_URL}/papers/${encodeURIComponent(paperId)}`);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const result = await response.json();
            
            if (!result.success) {
                throw new Error(result.error || '获取论文详情失败');
            }

            return result.data;
        } catch (error) {
            console.error('获取论文详情失败:', error);
            
            // 如果后端服务不可用，返回模拟数据
            if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
                console.warn('后端服务不可用，返回模拟数据');
                return this.getMockPaperDetail(paperId);
            }
            
            throw error;
        }
    }

    /**
     * 获取CS分类列表
     * @returns {Promise<Array>} 分类列表
     */
    static async getCategories() {
        try {
            const response = await fetch(`${this.BASE_URL}/categories`);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const result = await response.json();
            
            if (!result.success) {
                throw new Error(result.error || '获取分类列表失败');
            }

            return result.data || [];
        } catch (error) {
            console.error('获取分类列表失败:', error);
            
            // 如果后端服务不可用，返回模拟数据
            if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
                console.warn('后端服务不可用，返回模拟分类数据');
                return this.getMockCategories();
            }
            
            throw error;
        }
    }

    /**
     * 获取模拟论文数据（用于后端服务不可用时的降级处理）
     * @param {string} category - 分类
     * @param {number} limit - 数量
     * @returns {Array} 模拟论文数据
     */
    static getMockPapers(category = '', limit = 10) {
        const mockPapers = [
            {
                id: '2401.00001',
                title: 'A Survey of Machine Learning Techniques',
                authors: ['John Doe', 'Jane Smith'],
                abstract: 'This paper provides a comprehensive survey of machine learning techniques including supervised learning, unsupervised learning, and reinforcement learning.',
                categories: ['cs.LG', 'cs.AI'],
                primary_category: 'cs.LG',
                published: '2024-01-01',
                pdf_url: 'https://arxiv.org/pdf/2401.00001.pdf'
            },
            {
                id: '2401.00002',
                title: 'Deep Learning for Computer Vision',
                authors: ['Alice Johnson', 'Bob Wilson'],
                abstract: 'Recent advances in deep learning have revolutionized computer vision applications such as image classification, object detection, and semantic segmentation.',
                categories: ['cs.CV'],
                primary_category: 'cs.CV',
                published: '2024-01-01',
                pdf_url: 'https://arxiv.org/pdf/2401.00002.pdf'
            },
            {
                id: '2401.00003',
                title: 'Natural Language Processing with Transformers',
                authors: ['Charlie Brown', 'David Lee'],
                abstract: 'Transformer models have significantly improved natural language processing tasks including machine translation, text generation, and sentiment analysis.',
                categories: ['cs.CL'],
                primary_category: 'cs.CL',
                published: '2024-01-01',
                pdf_url: 'https://arxiv.org/pdf/2401.00003.pdf'
            },
            {
                id: '2401.00004',
                title: 'Reinforcement Learning in Robotics',
                authors: ['Eva Martinez', 'Frank Chen'],
                abstract: 'This paper explores the application of reinforcement learning algorithms in robotics for tasks such as manipulation, navigation, and control.',
                categories: ['cs.RO', 'cs.LG'],
                primary_category: 'cs.RO',
                published: '2024-01-01',
                pdf_url: 'https://arxiv.org/pdf/2401.00004.pdf'
            },
            {
                id: '2401.00005',
                title: 'Software Engineering Best Practices',
                authors: ['Grace Wang', 'Henry Liu'],
                abstract: 'An overview of modern software engineering practices including agile development, continuous integration, and test-driven development.',
                categories: ['cs.SE'],
                primary_category: 'cs.SE',
                published: '2024-01-01',
                pdf_url: 'https://arxiv.org/pdf/2401.00005.pdf'
            }
        ];

        // 根据分类过滤
        let filteredPapers = mockPapers;
        if (category && category !== 'cs') {
            filteredPapers = mockPapers.filter(paper => 
                paper.categories.includes(category)
            );
        }

        // 限制返回数量
        return filteredPapers.slice(0, limit);
    }

    /**
     * 获取模拟论文详情
     * @param {string} paperId - 论文ID
     * @returns {Object} 模拟论文详情
     */
    static getMockPaperDetail(paperId) {
        const mockPapers = this.getMockPapers();
        const paper = mockPapers.find(p => p.id === paperId);
        
        if (!paper) {
            throw new Error('论文未找到');
        }

        // 添加更多详情信息
        return {
            ...paper,
            bibtex: `@article{${paper.id},\n  title={${paper.title}},\n  author={${paper.authors.join(' and ')}},\n  journal={arXiv preprint},\n  year={2024},\n  eprint={${paper.id}}\n}`,
            citation: `${paper.authors.join(', ')}. "${paper.title}". arXiv preprint ${paper.id} (2024).`
        };
    }

    /**
     * 获取模拟分类列表
     * @returns {Array} 模拟分类数据
     */
    static getMockCategories() {
        return [
            { code: 'cs.AI', name: 'Artificial Intelligence' },
            { code: 'cs.CL', name: 'Computation and Language' },
            { code: 'cs.CV', name: 'Computer Vision' },
            { code: 'cs.LG', name: 'Machine Learning' },
            { code: 'cs.NE', name: 'Neural and Evolutionary Computing' },
            { code: 'cs.RO', name: 'Robotics' },
            { code: 'cs.SE', name: 'Software Engineering' },
            { code: 'cs.PL', name: 'Programming Languages' },
            { code: 'cs.DS', name: 'Data Structures and Algorithms' },
            { code: 'cs.DB', name: 'Databases' }
        ];
    }

    /**
     * 检查后端服务状态
     * @returns {Promise<boolean>} 服务是否可用
     */
    static async checkServiceStatus() {
        try {
            const response = await fetch(`${this.BASE_URL}/papers?limit=1`);
            return response.ok;
        } catch (error) {
            return false;
        }
    }

    /**
     * 设置API基础URL
     * @param {string} baseUrl - 新的基础URL
     */
    static setBaseUrl(baseUrl) {
        this.BASE_URL = baseUrl;
    }
}

// 导出ApiService类
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ApiService;
}