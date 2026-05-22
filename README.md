# GitHub 仓库体检工具

GitHub 仓库体检工具用于分析公开 GitHub 仓库的项目热度、维护活跃度、语言结构和健康评分，并可接入兼容 OpenAI 接口的 LLM 生成 AI 项目点评。

## 功能

- 输入公开 GitHub 仓库 URL 并实时分析
- 展示 Star、Fork、Watchers、Open Issues、主语言、License、更新时间等指标
- 用环形图展示编程语言分布
- 规则评分满分 100，覆盖热度、活跃度、维护完整度、社区信号和语言健康度
- 可选接入兼容 OpenAI `/chat/completions` 的模型，输出中文 AI 总评、优点、风险和改进建议
- 无 LLM Key 或 LLM 调用失败时自动降级，核心功能仍可跑通

## 项目结构

```text
.
├── backend/              # FastAPI 后端
├── frontend/             # React + Vite 前端
├── .gitignore
└── README.md
```

## 一键运行

Windows 下直接在项目根目录运行：

```powershell
.\start.bat
```

这个脚本会自动完成：

- 创建后端 Python 虚拟环境
- 安装后端依赖
- 首次运行时创建 `backend/.env`
- 安装前端依赖
- 分别启动后端和前端
- 打开前端页面

前端地址：

```text
http://127.0.0.1:5173
```

后端地址：

```text
http://127.0.0.1:8000
```

如果 `backend/.env` 已经存在，脚本不会覆盖它。

`frontend/node_modules`、`backend/.venv` 和 `frontend/dist` 都是可重新生成的目录，不需要提交到 GitHub。删掉它们之后，重新运行 `.\start.bat` 会自动恢复依赖并启动项目；如果只想验证依赖安装，可以运行：

```powershell
.\start.bat --install-only
```

## 手动运行

下面是手动启动方式，适合需要分别调试前端或后端时使用。

### 后端运行

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
if (!(Test-Path .env)) { copy .env.example .env }
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

如果 PowerShell 禁止激活脚本，也可以直接使用：

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

后端健康检查：

```text
http://127.0.0.1:8000/api/health
```

### 前端运行

Windows PowerShell 下建议使用 `npm.cmd`，避免 `npm.ps1` 执行策略限制。

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

浏览器打开：

```text
http://127.0.0.1:5173
```

## 环境变量

后端配置文件位于 `backend/.env`，可以从 `backend/.env.example` 复制。

```env
GITHUB_TOKEN=
LLM_API_KEY=
LLM_BASE_URL=https://token-plan-sgp.xiaomimimo.com/v1
LLM_MODEL=mimo-v2.5-pro
FRONTEND_ORIGINS=http://127.0.0.1:5173,http://localhost:5173
```

说明：

- `GITHUB_TOKEN` 可选，用于提高 GitHub API rate limit。
- `LLM_API_KEY` 可选。留空时使用规则评分和本地建议。
- `LLM_BASE_URL` 默认使用 Mimo OpenAI-compatible 地址，也可以替换为其他兼容服务。
- `LLM_MODEL` 可改为实际要调用的模型名称。
- 请不要把真实密钥提交到代码仓库。

## 测试

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest
```

## 推荐演示仓库

- `https://github.com/facebook/react`
- `https://github.com/python/cpython`
- `https://github.com/vercel/next.js`
