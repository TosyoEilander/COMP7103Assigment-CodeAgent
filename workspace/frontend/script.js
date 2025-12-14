// 主页交互逻辑
class HomePage {
    constructor() {
        this.currentCategory = 'all';
        this.currentPage = 1;
        this.isLoading = false;
        this.hasMore = true;
        
        this.initializeElements();
        this.bindEvents();
        this.loadCategories();  // 先加载分类
        this.loadPapers();
    }

    initializeElements() {
        // 分类导航相关元素
        this.categoryNav = document.querySelector('.nav-scroll');
        this.papersContainer = document.getElementById('papersContainer');
        this.emptyState = document.getElementById('emptyState');
        this.loadingIndicator = document.getElementById('loadingIndicator');
        this.papersCount = document.getElementById('papersCount');
        this.countNumber = document.getElementById('countNumber');
        this.loadMoreBtn = document.getElementById('loadMoreBtn');
    }

    async loadCategories() {
        try {
            const categories = await ApiService.getCategories();
            
            // CS分类的友好名称映射
            const categoryNames = {
                'all': '全部',
                'ai': '人工智能',
                'cv': '计算机视觉',
                'nlp': '自然语言处理',
                'ml': '机器学习',
                'systems': '系统',
                'security': '安全',
                'networks': '网络',
                'db': '数据库',
                'se': '软件工程',
                'theory': '理论',
                'robotics': '机器人',
                'graphics': '图形学',
                'hci': '人机交互'
            };
            
            // 清空现有按钮
            this.categoryNav.innerHTML = '';
            
            // 创建分类按钮
            categories.forEach((cat, index) => {
                const button = document.createElement('button');
                button.className = `category-btn ${index === 0 ? 'active' : ''}`;
                button.dataset.category = cat.code;
                
                const icon = document.createElement('span');
                icon.className = 'category-icon';
                icon.textContent = '📁';
                
                const name = document.createElement('span');
                name.className = 'category-name';
                name.textContent = categoryNames[cat.code] || cat.name;
                
                button.appendChild(icon);
                button.appendChild(name);
                this.categoryNav.appendChild(button);
            });
            
            // 重新绑定分类按钮事件
            this.bindCategoryEvents();
            
        } catch (error) {
            console.error('加载分类失败:', error);
        }
    }

    bindEvents() {
        // 加载更多事件
        this.loadMoreBtn.addEventListener('click', () => {
            this.loadMorePapers();
        });

        // 论文卡片点击事件（委托）
        this.papersContainer.addEventListener('click', (e) => {
            const paperCard = e.target.closest('.paper-card');
            if (paperCard) {
                this.handlePaperClick(paperCard);
            }
        });
    }

    bindCategoryEvents() {
        // 绑定分类切换事件
        const categoryBtns = document.querySelectorAll('.category-btn');
        categoryBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                this.handleCategoryChange(btn);
            });
        });
    }

    handleCategoryChange(selectedBtn) {
        // 更新激活状态
        document.querySelectorAll('.category-btn').forEach(btn => 
            btn.classList.remove('active')
        );
        selectedBtn.classList.add('active');

        // 更新当前分类
        this.currentCategory = selectedBtn.dataset.category;
        this.currentPage = 1;
        this.hasMore = true;

        // 重新加载论文
        this.loadPapers();
    }

    async loadPapers() {
        if (this.isLoading) return;

        this.isLoading = true;
        this.showLoading();

        try {
            const papers = await ApiService.getPapers(this.currentCategory, 1, 20);
            
            if (papers && papers.length > 0) {
                this.displayPapers(papers, true);
                this.updatePapersCount(papers.length);
                this.hideEmptyState();
            } else {
                this.showEmptyState();
                this.updatePapersCount(0);
            }
        } catch (error) {
            console.error('加载论文失败:', error);
            this.showError('加载论文失败，请稍后重试');
        } finally {
            this.isLoading = false;
            this.hideLoading();
        }
    }

    async loadMorePapers() {
        if (this.isLoading || !this.hasMore) return;

        this.currentPage++;
        this.isLoading = true;
        this.loadMoreBtn.disabled = true;
        this.loadMoreBtn.textContent = '加载中...';

        try {
            const papers = await ApiService.getPapers(this.currentCategory, this.currentPage, 20);
            
            if (papers && papers.length > 0) {
                this.displayPapers(papers, false);
            } else {
                this.hasMore = false;
                this.loadMoreBtn.textContent = '没有更多了';
            }
        } catch (error) {
            console.error('加载更多失败:', error);
            this.currentPage--;
        } finally {
            this.isLoading = false;
            this.loadMoreBtn.disabled = false;
            if (this.hasMore) {
                this.loadMoreBtn.textContent = '加载更多';
            }
        }
    }

    displayPapers(papers, clearExisting = true) {
        if (clearExisting) {
            this.papersContainer.innerHTML = '';
        }

        papers.forEach(paper => {
            const card = this.createPaperCard(paper);
            this.papersContainer.appendChild(card);
        });
    }

    createPaperCard(paper) {
        const card = document.createElement('div');
        card.className = 'paper-card';
        card.dataset.paperId = paper.id;

        const title = document.createElement('h3');
        title.className = 'paper-title';
        title.textContent = paper.title;

        const authors = document.createElement('p');
        authors.className = 'paper-authors';
        authors.textContent = paper.authors.slice(0, 3).join(', ') + 
            (paper.authors.length > 3 ? ' et al.' : '');

        const abstract = document.createElement('p');
        abstract.className = 'paper-abstract';
        abstract.textContent = paper.abstract.substring(0, 200) + '...';

        const meta = document.createElement('div');
        meta.className = 'paper-meta';

        const category = document.createElement('span');
        category.className = 'paper-category';
        category.textContent = paper.primary_category || paper.categories[0] || 'CS';

        const date = document.createElement('span');
        date.className = 'paper-date';
        date.textContent = paper.published;

        meta.appendChild(category);
        meta.appendChild(date);

        card.appendChild(title);
        card.appendChild(authors);
        card.appendChild(abstract);
        card.appendChild(meta);

        return card;
    }

    handlePaperClick(paperCard) {
        const paperId = paperCard.dataset.paperId;
        window.location.href = `paper_detail.html?id=${paperId}`;
    }

    showLoading() {
        if (this.loadingIndicator) {
            this.loadingIndicator.style.display = 'flex';
        }
    }

    hideLoading() {
        if (this.loadingIndicator) {
            this.loadingIndicator.style.display = 'none';
        }
    }

    showEmptyState() {
        this.emptyState.style.display = 'flex';
        this.papersContainer.style.display = 'none';
    }

    hideEmptyState() {
        this.emptyState.style.display = 'none';
        this.papersContainer.style.display = 'grid';
    }

    updatePapersCount(count) {
        if (this.countNumber) {
            this.countNumber.textContent = count;
        }
    }

    updateLoadMoreButton() {
        if (this.loadMoreBtn) {
            this.loadMoreBtn.style.display = this.hasMore ? 'block' : 'none';
        }
    }

    showError(message) {
        alert(message);
    }
}

// 页面加载完成后初始化主页
document.addEventListener('DOMContentLoaded', () => {
    // 只在主页初始化
    if (!window.location.pathname.includes('paper_detail.html')) {
        new HomePage();
    }
});