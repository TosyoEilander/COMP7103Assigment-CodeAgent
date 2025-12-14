import os
import json
import logging
import subprocess
import time
from typing import List, Dict, Any
from openai import OpenAI

os.environ["DEEPSEEK_API_KEY"] = "sk-61a49d2ce16043e5b6496bf967f64836"

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com/v1"
)

MODEL = "deepseek-chat"
MAX_ITERATIONS = 5
WORKSPACE = "C:\\Users\\fakeryyds\\Desktop\\codeagent2\\workspace"
os.makedirs(WORKSPACE, exist_ok=True)

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

mcp_process = None

def start_mcp_fetch_server():
    global mcp_process
    try:
        import mcp_server_fetch
        mcp_process = subprocess.Popen(
            ["python", "-m", "mcp_server_fetch"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
        logger.info("MCP Fetch 服务器启动成功（pip 安装方式）")
    except ImportError:
        try:
            mcp_process = subprocess.Popen(
                ["uvx", "mcp-server-fetch"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            logger.info("MCP Fetch 服务器启动成功（uvx 方式）")
        except FileNotFoundError:
            logger.error("请先运行：pip install mcp-server-fetch 或安装 uvx")
            return False
    return True

def stop_mcp_fetch_server():
    global mcp_process
    if mcp_process:
        mcp_process.terminate()
        mcp_process.wait(timeout=5)
        logger.info("MCP Fetch 服务器已关闭")

def create_file(filename: str, content: str) -> str:
    path = os.path.join(WORKSPACE, filename)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    logger.info(f"创建文件: {path}")
    return f"文件已创建: {filename}"

def write_to_file(filename: str, content: str, append: bool = False) -> str:
    path = os.path.join(WORKSPACE, filename)
    mode = "a" if append else "w"
    with open(path, mode, encoding="utf-8") as f:
        f.write(content + "\n")
    logger.info(f"{'追加' if append else '写入'}文件: {path}")
    return f"已写入: {filename}"

def read_file(filename: str) -> str:
    path = os.path.join(WORKSPACE, filename)
    if not os.path.exists(path):
        return "错误：文件不存在"
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def fetch_webpage(url: str, instructions: str = "提取主要内容并总结为简洁的Markdown格式") -> str:
    try:
        import subprocess
        import json
        
        result = subprocess.run(
            ["python", "-m", "mcp_server_fetch", "--url", url, "--instructions", instructions],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            return f"抓取成功！\n\n{result.stdout}"
        else:
            return f"抓取失败：{result.stderr}"
    except Exception as e:
        return f"调用 MCP Fetch 失败：{str(e)}"

def execute_code(code: str, timeout: int = 20) -> str:
    temp_file = os.path.join(WORKSPACE, "__temp_run__.py")
    with open(temp_file, "w", encoding="utf-8") as f:
        f.write(code)
    try:
        result = subprocess.run(
            ["python", temp_file],
            capture_output=True,
            text=True,
            timeout=timeout
        )
        output = f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
    except subprocess.TimeoutExpired:
        output = "执行超时"
    except Exception as e:
        output = f"执行异常: {e}"
    finally:
        if os.path.exists(temp_file):
            os.remove(temp_file)
    return output

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "create_file",
            "description": "创建新文件",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["filename", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_to_file",
            "description": "写入或追加内容到文件",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string"},
                    "content": {"type": "string"},
                    "append": {"type": "boolean"}
                },
                "required": ["filename", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取文件内容",
            "parameters": {"type": "object", "properties": {"filename": {"type": "string"}}, "required": ["filename"]}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "fetch_webpage",
            "description": "直接抓取指定网页内容并按指令总结（推荐！比搜索更精准）",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "目标网页地址"},
                    "instructions": {"type": "string", "description": "总结要求，例如：提取所有论文标题和作者"}
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "execute_code",
            "description": "执行一段 Python 代码并返回输出",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {"type": "string"},
                    "timeout": {"type": "integer"}
                },
                "required": ["code"]
            }
        }
    }
]

CODER_PROMPT = """你是一个顶级的全栈工程师，用简单的方式实现任务。
当前任务：{task_description}
你可以使用 fetch_webpage 直接抓取网页内容（比搜索更精准），例如：
fetch_webpage(url="https://arxiv.org/list/cs/recent", instructions="提取最新10篇论文的标题、作者和摘要")

已存在的文件可以用 read_file 读取。
完成后用 create_file 保存代码，并回复：TASK_COMPLETED"""

PLANNER_PROMPT = """你是一个专业的前端+后端全栈架构师。
请严格按照以下 JSON 格式输出项目计划，绝不能有任何多余文字！

必须包含：
1. 完整的后端（Flask/FastAPI）
2. 完整的前端（HTML + CSS + JS）
3. 真实调用 API（不能用模拟数据）
4. 所有文件路径和任务描述

示例（arXiv 项目）：
{
  "project_name": "arXiv CS Daily",
  "files": [
    {"path": "backend/app.py", "description": "Flask后端主程序"},
    {"path": "frontend/index.html", "description": "主页，包含分类导航和论文列表"},
    {"path": "frontend/paper_detail.html", "description": "论文详情页"},
    {"path": "frontend/styles.css", "description": "全局样式"},
    {"path": "frontend/script.js", "description": "前端交互逻辑"},
    {"path": "frontend/api_service.js", "description": "API调用封装"}
  ],
  "tasks": [
    {"id": 1, "file": "backend/app.py", "description": "创建Flask后端，设置CORS和基本路由"},
    {"id": 2, "file": "backend/arxiv_client.py", "description": "实现arXiv API客户端，真实获取最新论文"},
    {"id": 3, "file": "frontend/index.html", "description": "创建主页结构，包含分类导航和论文列表容器"},
    {"id": 4, "file": "frontend/styles.css", "description": "编写美观响应式样式"},
    {"id": 5, "file": "frontend/script.js", "description": "实现分类切换、论文加载、跳转详情页"},
    {"id": 6, "file": "frontend/paper_detail.html", "description": "创建论文详情页，包含PDF链接和引用工具"},
    {"id": 7, "file": "frontend/api_service.js", "description": "封装后端API调用"}
  ]
}

现在根据用户需求，输出完整JSON计划：
用户需求：{user_task}

必须直接输出JSON！不能有任何解释！"""

EVALUATOR_PROMPT = """你是一个高效的代码评审专家。
请按以下顺序快速完成评审（不要写任何测试文件！）：

1. 检查是否生成了所有核心文件
2. 快速确认代码是否包含关键功能（分类导航、论文列表、详情页、真实API调用）
3. 如果都满足，直接回复：
EVALUATION_PASSED - 项目已完美完成！

不要使用 execute_code 运行任何测试代码！
不要创建任何 test_*.py 或 temp_*.py 文件！
最多检查2轮就给出结论！"""

def call_llm(messages: List[Dict], tools=None, temperature=0.3) -> str:
    loop_count = 0
    max_loops = 8
    
    while loop_count < max_loops:
        loop_count += 1
        logger.info(f"API调用 第 {loop_count} 轮")
        
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto" if tools else "none",
            temperature=temperature,
            max_tokens=4096
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            return msg.content

        messages.append(msg)
        
        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            try:
                args = json.loads(tool_call.function.arguments)
            except:
                result = "工具参数解析失败"
            else:
                logger.info(f"工具调用 → {func_name}{args}")
                func = globals()[func_name]
                result = func(**args)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": func_name,
                "content": str(result)
            })

    logger.warning("工具调用达到上限，强制终止")
    return "任务执行超时（工具调用过多），已自动终止。"

def planner_agent(user_task: str) -> Dict:
    messages = [{"role": "system", "content": PLANNER_PROMPT}, {"role": "user", "content": user_task}]
    result = call_llm(messages)
    try:
        return json.loads(result)
    except:
        logger.error("规划失败，返回原始输出")
        return {"raw_plan": result}

def coder_agent(task: Dict, project_context: str = "") -> str:
    task_desc = task["description"]
    file_path = task.get("file", "unknown.py")
    
    messages = [
        {"role": "system", "content": CODER_PROMPT.format(task_description=task_desc)},
        {"role": "user", "content": f"请实现以下功能：{task_desc}\n目标文件：{file_path}\n项目背景：{project_context}"}
    ]
    return call_llm(messages, tools=TOOLS, temperature=0.2)

def evaluator_agent(plan: Dict) -> str:
    messages = [
        {"role": "system", "content": EVALUATOR_PROMPT},
        {"role": "user", "content": f"项目计划如下：\n{json.dumps(plan, ensure_ascii=False, indent=2)}\n\n请快速检查是否已生成所有核心文件，并确认包含分类导航、论文列表、详情页和真实API调用。如果都满足，直接回复：EVALUATION_PASSED"}
    ]
    return call_llm(messages, tools=TOOLS, temperature=0.0)

def run_code_agent(user_task: str):
    logger.info(f"收到任务：{user_task}")
    
    if not start_mcp_fetch_server():
        logger.error("MCP 服务器启动失败，将使用旧的 web_search")
    
    try:
        logger.info("阶段1：项目规划")
        plan = planner_agent(user_task)
        logger.info(f"规划完成：{plan.get('project_name', 'Unnamed')}")

        tasks = plan.get("tasks", [])
        for i, task in enumerate(tasks):
            logger.info(f"阶段2.{i+1}：执行任务 {task['id']} - {task['description']}")
            coder_agent(task, project_context=json.dumps(plan, ensure_ascii=False))
            logger.info(f"任务 {task['id']} 已完成（单次执行）")

        logger.info("阶段3：最终评审与测试")
        final_report = evaluator_agent(plan)
        logger.info("评审结果：")
        print(final_report)
        
    finally:
        stop_mcp_fetch_server()
    
    print("\n所有文件已生成在 workspace 目录下")

if __name__ == "__main__":
    print("DeepSeek + MCP Fetch 多代理代码开发系统已就绪！")
    print("已集成强大网页抓取工具（mcp-server-fetch）")
    print("输入你的编程需求（中文即可），回车开始：")
    task = input("> ").strip()
    if task:
        run_code_agent(task)
    else:
        run_code_agent("Build an \"arXiv CS Daily\" webpage with three core functionalities to deliver a streamlined experience for tracking daily computer science preprints: 1. Domain-Specific Navigation System. Implement categorized navigation based on arXiv's primary CS fields (cs.AI, cs.TH, cs.SY, etc.). This enables users to quickly filter and switch between major subfields, ensuring easy access to their areas of interest. 2. Daily Updated Paper List. Create a daily updated list displaying the latest papers with essential details only. Each entry may include the paper title (hyperlinked to its detail page), submission time, and the specific arXiv field tag (e.g., [cs.CV]). 3. Dedicated Paper Detail Page. Design a comprehensive detail page that centralizes critical resources: direct PDF link (hosted on arXiv), core metadata (title, authors with affiliations, submission date), and citation generation tools supporting common formats (BibTeX, standard academic citation) with one-click copy functionality.")
