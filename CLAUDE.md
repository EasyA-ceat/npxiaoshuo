# CLAUDE.md

本文件为 Claude Code (claude.ai/code) 提供在本代码仓库工作时的指导说明。

## 项目概览
这是一个基于 LangGraph 构建的 AI 智能体/工作流项目，使用 Python 开发，依托 Coze 编码 SDK 生态实现智能体开发、运行时管理和日志功能。

## 环境配置
1. 安装依赖：
   - 非 Windows 系统：`pip install -r requirements.txt`
   - Windows 系统：`pip install -r requirements-windows.txt`

## 常用命令
### 开发流程
- 运行完整工作流：`bash scripts/local_run.sh -m flow`
- 运行单个节点：`bash scripts/local_run.sh -m node -n <节点名称>`
- 启动 HTTP API 服务（默认端口 5000）：`bash scripts/http_run.sh -m http -p <端口号>`
- 环境初始化：`bash scripts/setup.sh`
- 项目打包部署：`bash scripts/pack.sh`

## 代码架构
### 核心结构
- `/src/main.py`：本地执行和 HTTP 服务的统一入口，包含 `GraphService` 服务，负责管理 LangGraph 智能体/工作流的执行、流式输出和错误处理。
- `/src/agents/`：智能体定义（作为智能体项目运行时使用）
- `/src/graphs/`：LangGraph 状态图/工作流定义（作为工作流项目运行时使用）
- `/src/tools/`：智能体/工作流可调用的自定义工具实现
- `/src/utils/`：共享工具函数和通用辅助方法
- `/src/storage/`：数据存储和持久化层实现
- `/config/agent_llm_config.json`：智能体的大模型配置
- `/scripts/`：用于项目运行、测试和部署的 Shell 脚本

### 关键模式
- 项目使用 `coze_coding_utils` 中的 `graph_helper` 自动检测当前是作为智能体项目还是工作流项目运行
- 支持同步执行和流式输出两种模式，同时适配本地调用和 HTTP 调用场景
- 所有日志通过 `coze_coding_utils` 日志工具标准化输出，同时写入文件和控制台
