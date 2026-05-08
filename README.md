# AI-DevFlow - 个人全栈开发 AI 助手

> 基于 Mimo API 构建的自动化开发工作流，实现「需求分析 → 代码生成 → 测试验证 → 部署」的完整闭环

---

## 项目简介

AI-DevFlow 是一个个人全栈开发 AI 助手，通过 Mimo API 实现智能化的开发工作流自动化。系统将开发任务拆解为多个 AI Agent 协同工作，支持从需求分析到代码生成的全链路自动化。

### 核心数据

| 指标 | 数据 |
|------|------|
| 开发者 | 1 人（全栈独立开发） |
| 日均 Token 消耗 | 约 200-300 万 |
| 开发效率提升 | 约 60% |
| 代码生成准确率 | 约 85% |
| 支持项目类型 | Web 全栈、API 服务、脚本工具 |

---

## 架构设计

### 多 Agent 协同工作流

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   Planner    │───▶│   Coder      │───▶│   Tester     │───▶│   Deployer   │
│  需求规划     │    │  代码生成     │    │  测试验证     │    │  部署执行     │
└──────────────┘    └──────────────┘    └──────────────┘    └──────────────┘
       │                   │                   │                   │
       ▼                   ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  任务拆解     │    │  框架适配     │    │  用例生成     │    │  CI/CD 集成  │
│  技术选型     │    │  代码优化     │    │  质量检查     │    │  环境配置     │
└──────────────┘    └──────────────┘    └──────────────┘    └──────────────┘
```

### 工作流程说明

1. **Planner Agent（需求规划）**
   - 接收自然语言需求描述
   - 拆解为可执行的技术任务
   - 生成技术选型建议
   - 输出开发计划文档

2. **Coder Agent（代码生成）**
   - 根据计划生成项目脚手架
   - 实现具体功能模块
   - 自动生成 API 文档
   - 代码风格统一格式化

3. **Tester Agent（测试验证）**
   - 生成单元测试用例
   - 执行代码质量检查
   - 识别潜在问题
   - 提供修复建议

4. **Deployer Agent（部署执行）**
   - 生成 Docker 配置
   - 编写 CI/CD 流水线
   - 环境变量管理
   - 部署验证检查

---

## 快速开始

### 环境要求

- Python 3.9+
- 有效的 Mimo API Key

### 安装

```bash
# 克隆项目
git clone https://github.com/kelis-daisiki/mimo-assist.git
cd ai-devflow

# 安装依赖
pip install -r requirements.txt

# 配置 API Key
cp .env.example .env
# 编辑 .env，填入你的 Mimo API Key
```

### 使用示例

```python
from ai_devflow import DevFlow

# 初始化开发流
flow = DevFlow()

# 输入需求，自动生成项目
result = flow.generate(
    requirement="创建一个 FastAPI 用户管理系统，包含注册、登录、权限管理",
    tech_stack="fastapi + sqlalchemy + postgresql",
    output_dir="./output"
)

print(f"项目已生成: {result.project_path}")
```

---

## 项目结构

```
ai-devflow/
├── README.md
├── requirements.txt
├── .env.example
├── config.yaml
├── ai_devflow/
│   ├── __init__.py
│   ├── main.py              # 主入口
│   ├── config.py            # 配置管理
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base.py          # Agent 基类
│   │   ├── planner.py       # 需求规划 Agent
│   │   ├── coder.py         # 代码生成 Agent
│   │   ├── tester.py        # 测试验证 Agent
│   │   └── deployer.py      # 部署执行 Agent
│   ├── core/
│   │   ├── __init__.py
│   │   ├── mimo_client.py   # Mimo API 客户端
│   │   ├── prompt_templates.py  # Prompt 模板
│   │   └── code_generator.py    # 代码生成器
│   ├── templates/
│   │   ├── fastapi/
│   │   ├── react/
│   │   └── nextjs/
│   └── utils/
│       ├── __init__.py
│       ├── logger.py        # 日志工具
│       └── metrics.py       # 指标统计
└── examples/
    ├── basic_usage.py
    └── full_workflow.py
```

---

## 功能特性

### 1. 需求驱动开发

用自然语言描述需求，AI 自动生成完整项目结构：

```python
# 示例：生成一个博客系统
flow.generate(
    requirement="一个支持 Markdown 的博客系统，包含文章管理、标签分类、评论功能",
    tech_stack="nextjs + prisma + mysql"
)
```

### 2. 智能代码生成

支持多种技术栈的脚手架生成：

| 技术栈 | 支持程度 | 生成内容 |
|--------|---------|---------|
| FastAPI + SQLAlchemy | ⭐⭐⭐⭐⭐ | 完整 CRUD + 认证 |
| React + TypeScript | ⭐⭐⭐⭐⭐ | 组件 + 状态管理 |
| Next.js | ⭐⭐⭐⭐⭐ | SSR/SSG + API Routes |
| Vue 3 | ⭐⭐⭐⭐ | 组合式 API + Pinia |

### 3. 自动化测试

自动生成测试用例并执行：

```python
from ai_devflow.agents.tester import TestAgent

tester = TestAgent()
result = tester.run(
    code_path="./output",
    test_type="unit"  # unit, integration, e2e
)
```

### 4. Prompt 模板管理

内置多种 Prompt 模板，支持自定义扩展：

```yaml
# config.yaml
prompts:
  code_generation:
    model: "mimo-coder"
    temperature: 0.2
    max_tokens: 4096
    system_prompt: |
      你是一个专业的全栈开发工程师...
  
  code_review:
    model: "mimo-coder"
    temperature: 0.1
    max_tokens: 2048
```

---

## 实际使用场景

### 场景 1：快速原型开发

> 使用 AI-DevFlow，我可以在 10 分钟内完成一个完整 API 服务的脚手架搭建，包括数据库模型、CRUD 接口、认证中间件和 API 文档。

### 场景 2：代码重构与优化

> 将现有代码输入 AI，获取重构建议和具体实现方案，代码质量显著提升。

### 场景 3：技术文档生成

> 基于代码自动生成技术文档、API 文档和使用说明，文档维护效率提升 80%。

---

## 指标统计

### Token 使用分析

```python
from ai_devflow.utils.metrics import TokenMetrics

metrics = TokenMetrics()
print(f"今日 Token 消耗: {metrics.today_tokens:,}")
print(f"本周 Token 消耗: {metrics.week_tokens:,}")
print(f"平均每次生成: {metrics.avg_tokens_per_generation:,}")
```

### 效率对比

| 任务 | 传统方式 | AI 辅助 | 提升 |
|------|---------|---------|------|
| 项目脚手架 | 30 分钟 | 2 分钟 | 93% |
| CRUD 接口 | 2 小时 | 15 分钟 | 87% |
| 单元测试 | 1 小时 | 10 分钟 | 83% |
| API 文档 | 45 分钟 | 5 分钟 | 89% |

---

## 配置说明

### .env 配置

```env
# Mimo API 配置
MIMO_API_KEY=your_api_key_here
MIMO_API_BASE=https://api.mimo.com/v1
MIMO_MODEL=mimo-coder

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=logs/devflow.log
```

### config.yaml 配置

```yaml
# 生成配置
generation:
  max_retries: 3
  timeout: 120
  output_format: "directory"  # directory, zip

# Agent 配置
agents:
  planner:
    enabled: true
    model: "mimo-coder"
  
  coder:
    enabled: true
    model: "mimo-coder"
    temperature: 0.2
  
  tester:
    enabled: true
    model: "mimo-coder"
  
  deployer:
    enabled: false  # 按需启用
```

---

## 示例项目

项目包含多个完整示例：

- `examples/basic_usage.py` - 基础使用示例
- `examples/full_workflow.py` - 完整工作流示例
- `examples/custom_template.py` - 自定义模板示例

---

## 许可证

MIT License

---

## 关于作者

- 独立全栈开发者
- 专注于 AI 辅助开发工作流
- 技术栈：Python / TypeScript / Go