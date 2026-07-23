# AI 智能伴侣聊天 (AI Smart Companion Chat)

一个基于 DeepSeek 大模型 API 的渐进式 AI 智能伴侣聊天项目，从最简 API 调用逐步演进到带会话管理的 Web 应用与后端 API 服务，覆盖 LLM 应用开发的核心技术链路。

---

## 项目概述

本项目以「AI 智能伴侣」为业务载体，按学习路径分为三个阶段脚本，分别演示了三种典型工程形态：

| 阶段 | 脚本 | 形态 | 核心技术点 |
|------|------|------|-----------|
| 01 | `01.deepseek.py` | 命令行脚本 | DeepSeek API 基础调用、非流式响应、System Prompt 人设 |
| 02 | `02.streamlit.py` | Web 交互应用 | Streamlit UI、流式输出、多会话持久化、动态人设 |
| 04 | `04_Fastapi.py` | 后端 API 服务 | FastAPI、异步 SQLAlchemy、MySQL 连接池 |

> 注：脚本编号存在跳跃（无 03），对应学习教程中的章节划分。

---

## 技术栈

- **大模型**：DeepSeek API（通过 OpenAI SDK 兼容协议接入，`base_url=https://api.deepseek.com`）
- **Web 框架**：Streamlit（前端交互）、FastAPI（后端接口）
- **异步数据库**：SQLAlchemy 2.x async + aiomysql + MySQL
- **运行时**：Python 3.13
- **依赖库**：`openai`、`streamlit`、`fastapi`、`uvicorn`、`sqlalchemy`、`aiomysql`

---

## 目录结构

```
ai-smart-companion-chat/
├── ai_bot/
│   ├── 01.deepseek.py          # 阶段一：DeepSeek API 基础调用
│   ├── 02.streamlit.py         # 阶段二：Streamlit 多会话聊天应用
│   ├── 04_Fastapi.py           # 阶段四：FastAPI + 异步 MySQL 后端
│   └── resources/
│       ├── data.json           # 伴侣角色配置（姓名/年龄/爱好）
│       ├── file.txt            # 示例文本资源
│       └── 拥抱.png             # Streamlit 应用 Logo
└── README.md
```

运行阶段二时，会在当前工作目录下自动生成 `sessions/` 目录用于持久化会话数据。

---

## 环境配置

### 1. 安装依赖

```bash
pip install openai streamlit fastapi uvicorn sqlalchemy aiomysql
```

### 2. 配置 API Key

通过环境变量注入 DeepSeek API Key（切勿硬编码到源码中）：

```bash
# Linux / macOS
export DEEPSEEK_API_KEY="your_deepseek_api_key"

# Windows PowerShell
$env:DEEPSEEK_API_KEY="your_deepseek_api_key"
```

### 3. 配置数据库（仅阶段四）

阶段四需要本地 MySQL 服务，连接信息见 `04_Fastapi.py`：

```python
ASYNC_DATABASE_URL = "mysql+aiomysql://root:123456@localhost:3306/fastapi_first?charset=utf8"
```

请按需修改用户名、密码、端口与库名，并预先创建目标数据库：

```sql
CREATE DATABASE fastapi_first CHARACTER SET utf8;
```

---

## 模块详解

### 阶段一：`01.deepseek.py` — API 基础调用

最小可运行的 LLM 交互脚本，验证 DeepSeek API 连通性与基本调用流程。

**关键技术点：**
- 通过 `openai.OpenAI` 客户端以兼容协议访问 DeepSeek，仅需替换 `base_url`。
- 使用 `chat.completions.create` 发起对话，通过 `messages` 列表构造多轮上下文。
- System Prompt 定义 AI 人设（"赖妃妃"，温柔可爱的语调）。
- 开启推理能力：`reasoning_effort="high"` + `extra_body={"thinking": {"type": "enabled"}}`。
- 非流式模式（`stream=False`），一次性返回完整结果。

**运行：**

```bash
python ai_bot/01.deepseek.py
```

---

### 阶段二：`02.streamlit.py` — 多会话 Web 应用

完整的 AI 伴侣聊天 Web 应用，是本项目的核心模块。

**功能特性：**
- **流式输出**：`stream=True`，逐 chunk 渲染响应，使用 `st.empty()` 占位组件实现打字机效果。
- **多会话管理**：每个会话以时间戳（`%Y-%m-%d_%H-%M-%S`）命名，独立持久化为 JSON 文件至 `sessions/` 目录。
- **会话生命周期**：新建、加载、删除会话；删除当前会话后自动切换至新会话。
- **动态人设**：侧边栏可实时编辑伴侣名称与性格描述，通过 `%s` 模板拼接注入 System Prompt。
- **上下文记忆**：将 `st.session_state.messages`（含历史消息）解包传入 `messages`，实现多轮对话上下文保持。
- **状态管理**：基于 Streamlit 的 `session_state` 维护 `messages`、`name`、`nature`、`current_session` 四类状态。

**会话数据结构：**

```json
{
  "name": "妃妃",
  "nature": "你是一名非常可爱的AI助理...",
  "current_session": "2026-07-23_20-09-43",
  "messages": [
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
  ]
}
```

**运行：**

```bash
streamlit run ai_bot/02.streamlit.py
```

> 运行目录需为项目根目录，以保证 `ai_bot/resources/拥抱.png` Logo 路径与 `sessions/` 写入路径正确。

---

### 阶段四：`04_Fastapi.py` — 异步后端 API

基于 FastAPI 的异步后端骨架，演示异步数据库引擎的创建与连接池配置，为后续接入持久化存储做准备。

**关键技术点：**
- **异步引擎**：`create_async_engine` 创建异步 SQLAlchemy 引擎，驱动为 `aiomysql`。
- **连接池调优**：`pool_size=10`（活跃连接数）+ `max_overflow=20`（溢出连接数），`echo=True` 输出 SQL 日志便于调试。
- **接口定义**：`@app.get` 装饰器声明路由，函数返回值自动序列化为 JSON 响应。
- **服务启动**：通过 `uvicorn` ASGI 服务器运行，监听 `127.0.0.1:8000`。

**暴露接口：**

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | 健康检查，返回 `{"message": "Hello World"}` |
| GET | `/users` | 返回示例用户列表 |

**运行：**

```bash
python ai_bot/04_Fastapi.py
# 或
uvicorn ai_bot.04_Fastapi:app --reload --port 8000
```

启动后访问交互式文档：`http://127.0.0.1:8000/docs`

---

## 技术要点总结

### LLM 调用模式对比

| 维度 | 阶段一（非流式） | 阶段二（流式） |
|------|-----------------|---------------|
| `stream` 参数 | `False` | `True` |
| 响应解析 | `response.choices[0].message.content` | 遍历 `chunk.choices[0].delta.content` 累加 |
| 用户体验 | 等待后一次性返回 | 打字机式逐字渲染 |
| 适用场景 | 后端批处理、结构化输出 | 前端实时交互 |

### 上下文管理

阶段二通过「System Prompt 模板拼接 + 历史消息解包」实现上下文记忆：

```python
messages=[
    {"role": "system", "content": system_prompt % (name, nature)},
    *st.session_state.messages  # 解包历史对话
]
```

`*` 解包运算符将历史消息列表展开并入 `messages` 数组，保证每轮请求都携带完整上下文。

### 会话持久化策略

采用「文件系统 + JSON」的轻量持久化方案，无外部数据库依赖：
- 写入：`json.dump` 序列化整个会话对象至 `sessions/<timestamp>.json`。
- 读取：遍历 `sessions/` 目录，按文件名（时间戳）倒序排列。
- 删除：`os.remove` 物理删除文件，同步更新内存状态。

该方案适合单机、低并发的学习场景；生产环境建议替换为数据库存储。

---

## 扩展方向

- [ ] 补全阶段三（`03` 脚本），串联 FastAPI 后端与 Streamlit 前端
- [ ] 将阶段二的文件系统会话存储迁移至 MySQL（复用阶段四的异步引擎）
- [ ] 接入向量数据库，实现基于 RAG 的长期记忆与知识库问答
- [ ] 抽象 LLM 客户端层，支持多模型切换（DeepSeek / OpenAI / 本地模型）
- [ ] 增加用户认证与多用户隔离

---

## 注意事项

1. **API Key 安全**：`DEEPSEEK_API_KEY` 必须通过环境变量注入，请勿提交至版本控制。
2. **模型名称**：代码中使用的 `deepseek-v4-flash` / `deepseek-v4-pro` 需以 DeepSeek 官方实际可用模型为准，必要时替换为 `deepseek-chat` 等官方模型标识。
3. **运行目录**：阶段二的资源路径与 `sessions/` 写入路径依赖工作目录，建议始终在项目根目录执行。
4. **数据库密码**：阶段四的连接串含明文密码，仅用于本地学习，生产环境应改用环境变量或密钥管理服务。
