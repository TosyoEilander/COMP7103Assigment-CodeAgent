# COMP7103Assigment-CodeAgent
🎯 项目概述

CodeAgent 是一个基于 DeepSeek API 构建的智能代码开发系统，采用多代理架构自动化完成全栈项目的规划、实现和评估。

🤖 智能多代理架构

规划器（Planner Agent）  
功能: 分析用户需求，生成完整项目架构和任务分解  
输出: JSON 格式项目计划，包含文件结构和任务清单  
特点: 严格遵循后端+前端+真实 API 调用的完整架构要求  

编码器（Coder Agent）  
功能: 按照规划实现具体代码文件，支持网页内容抓取  
工具: 集成文件操作、网页抓取、代码执行等多种工具  
策略: 优先使用 fetch_webpage 获取真实数据，避免模拟数据  

评估器（Evaluator Agent）  
功能: 快速评审代码完成度，确保核心功能完整性  
标准: 检查核心文件生成、关键功能实现、真实 API 调用  
效率: 最多检查2轮即给出结论，避免过度测试  

# 核心依赖
openai==1.12.0          # DeepSeek API 客户端  
mcp-server-fetch        # 网页抓取工具（可选）  

# 支持框架
Flask / FastAPI        # 后端框架  
HTML + CSS + JS        # 前端三件套   

# 🚀 快速开始指南  

## 1. 环境配置  

bash
安装 Python 3.8+ 环境  
python --version  

安装依赖包
pip install openai mcp-server-fetch  
## 2. API 密钥设置
方法一：环境变量设置
export DEEPSEEK_API_KEY="your-api-key-here"  

方法二：代码内设置（仅用于测试）
os.environ["DEEPSEEK_API_KEY"] = "sk-pleaseuseyourownkey"  
## 3. 运行系统
bash
python codeagent.py

## 启动系统
> python codeagent.py

## 输入需求示例
> 创建一个arXiv计算机科学日报网站，包含分类导航、最新论文列表和详情页

## 直接抓取网页内容
fetch_webpage(
    url="https://arxiv.org/list/cs/recent",
    instructions="提取最新10篇论文的标题、作者和摘要"
)

🔄 工作流程

阶段1：项目规划  

python
生成JSON格式项目计划
{
  "project_name": "arXiv CS Daily",
  "files": [
    {"path": "backend/app.py", "description": "Flask后端主程序"}
  ],
  "tasks": [
    {"id": 1, "file": "backend/app.py", "description": "创建Flask后端"}
  ]  
  阶段2：代码实现  

python
按任务顺序执行
for task in tasks:
    coder_agent(task, project_context)  
阶段3：最终评估  

python
检查项目完整性
if "EVALUATION_PASSED" in final_report:
    print("✅ 项目通过评估")  
📊 评估标准

必须满足的核心要求

✅ 生成所有规划的核心文件  
✅ 实现分类导航功能  
✅ 包含论文列表展示  
✅ 提供详情页面  
✅ 使用真实 API 数据（非模拟）  
通过标准

text
EVALUATION_PASSED - 项目完成！
⚠️ 注意事项与限制

安全提醒

🔒 API 密钥保护: 不要在公开代码中暴露真实密钥  
🌐 合规使用: 遵守目标网站的爬虫政策  
🛡️ 代码审查: 生成的代码需人工审查安全性  
使用限制

⏱️ API 限制: DeepSeek API 有调用频率限制  
📁 项目规模: 适合中小型项目，大型项目需分拆  
🔧 环境依赖: 需要稳定的网络连接  

常见问题

MCP 服务器启动失败
解决方案
pip install mcp-server-fetch
或
pip install uv && uvx mcp-server-fetch

调整超时设置
execute_code(code, timeout=30)

修改编码风格
CODER_PROMPT = "你是一个注重代码简洁性的工程师..."

调整评估标准
EVALUATOR_PROMPT = "你是一个严格的代码评审专家..."

🙏 致谢

感谢 DeepSeek 提供强大的 AI 模型支持
感谢 MCP 社区开发的网页抓取工具
感谢所有开源项目的贡献者
<div align="center"> <strong>COMP7103 Assignment - CodeAgent</strong><br> <em>智能代码开发系统 | 多代理架构 | 自动化全栈开发</em> </div>
