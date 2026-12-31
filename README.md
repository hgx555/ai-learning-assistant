# 寻源 · AI 智能学习助手

> 项目全称：**寻源：AI智能学习助手**  
> 赛题方向：赛题 1「AI 赋能学习生产力」

把课堂/讲座录音变成**可追溯、可纠错、可复习**的结构化笔记。

## 当前阶段

启动阶段：由仓库 owner 先完成 API 契约、Android 骨架、后端骨架和 CI；团队分工待启动工作完成后，再按 [docs/team.md](docs/team.md) 分发任务。

- 仓库地址：[github.com/hgx555/ai-learning-assistant](https://github.com/hgx555/ai-learning-assistant)
- 仓库 owner：[@hgx555](https://github.com/hgx555)
- 当前可见性：Public
- 默认分支：`main`（已开启分支保护）
- Android 应用名：**寻源**
- Android `applicationId`：`com.hgx555.xunyuan`

## 目标场景

大学生在课堂、讲座和小组学习中使用手机录音、拍课件；登录后获得可跳回原始录音/图片的结构化笔记，并通过主动回忆、追问和掌握度报告完成复习。

## 核心闭环

```text
登录 / 注册
  → 创建课程或讲座
  → 录音/拍照并上传
  → 转写/OCR + 结构化笔记
  → 来源时间戳/图片关联
  → 人工纠错
  → 自动出题 → 作答 → AI 反馈/追问
  → 掌握度与复习报告
```

## 已建立的项目骨架

| 部分 | 当前状态 |
|---|---|
| GitHub 仓库与 `main` 保护 | 已建立 |
| 团队规范文档 | 已建立；分工表暂缓填写 |
| Android 项目 | 已建立，Debug APK 已本地构建验证 |
| FastAPI 后端 | 已建立最小骨架与 `/api/v1/health` |
| GitHub Actions CI | 已加入工作流，等待首次推送运行 |
| API 契约 | 已冻结：`docs/api/openapi.json` + `docs/contracts/samples/`（方案 A，见 [docs/api/README.md](docs/api/README.md)） |

## 技术栈（已按本机环境核对）

| 层 | 统一选型 |
|---|---|
| Android IDE | Android Studio Otter 3 Feature Drop 2025.2.3 |
| Android 语言 | Kotlin 2.2.10（AGP 9 内置 Kotlin） |
| UI | Jetpack Compose + Material 3；Compose BOM 2025.12.01 |
| Android 构建 | AGP 9.0.0；Gradle 9.1.0（Wrapper 固定）；JDK 21 |
| Android SDK | compileSdk 36 / targetSdk 36 / minSdk 26 |
| 客户端架构 | 单个 `:app` 模块 + package 分层；后续使用 ViewModel + StateFlow + Repository |
| 后端 | Python 3.12 + FastAPI + Uvicorn + Pydantic Settings |
| 数据（后续） | SQLite + SQLAlchemy；客户端 Room + DataStore |
| AI（后续） | 后端 Provider 适配层；`AI_PROVIDER=mock` / `real`；Key 只在后端 |
| CI / 发布 | GitHub Actions；APK 通过 GitHub Release 分发 |

> 之前规划中的 Android Studio Quail 4 / API 37 组合没有采用，因为本机已安装的是 Android Studio 2025.2.3 和 API 36，且 AGP 9.0.0、Gradle 9.1.0、Kotlin 2.2.10 均已缓存。当前组合可稳定构建，先以它为准。

## 仓库结构

```text
ai-learning-assistant/
├─ android/                         # 用 Android Studio 打开此目录
│  ├─ app/
│  │  └─ src/main/java/com/hgx555/xunyuan/
│  │     ├─ MainActivity.kt
│  │     └─ ui/
│  ├─ gradle/libs.versions.toml
│  ├─ gradle/wrapper/
│  └─ gradlew, gradlew.bat
├─ backend/
│  ├─ app/
│  │  ├─ main.py
│  │  ├─ api/v1/
│  │  ├─ core/
│  │  ├─ schemas/
│  │  └─ services/ai/
│  ├─ tests/
│  ├─ requirements.txt
│  ├─ requirements-dev.txt
│  └─ .env.example
├─ docs/
│  ├─ team.md
│  ├─ development.md
│  ├─ features.md
│  ├─ api/contract-options.md       # 3 套 API 草案与选型记录
│  ├─ api/README.md                 # 契约说明、校验规则与决策
│  ├─ api/openapi.json              # 已冻结的 API 契约
│  └─ contracts/samples/            # 样例 JSON（16 份）
├─ .github/workflows/ci.yml
├─ .github/pull_request_template.md
├─ .gitignore
├─ .editorconfig
├─ .gitattributes
└─ README.md
```

## 文档入口

| 文档 | 用途 |
|---|---|
| [docs/team.md](docs/team.md) | 后续团队分工与模块边界（当前暂缓） |
| [docs/development.md](docs/development.md) | 环境、版本、分支保护、PR/CI、契约约定 |
| [docs/features.md](docs/features.md) | P0/P1 功能、创新点、3 周排期 |
| [docs/api/contract-options.md](docs/api/contract-options.md) | 3 套 API 契约方案与选型记录 |
| [docs/api/README.md](docs/api/README.md) | 已冻结 API 契约的说明、校验规则与样例索引 |
| [docs/api/openapi.json](docs/api/openapi.json) | 已冻结的 OpenAPI 3.0 契约（42 路径 / 57 操作） |

## 登录约定

产品需要登录。当前推荐 MVP 方案：

- 邮箱 + 密码注册/登录；
- JWT Bearer Token；
- 注册后自动登录；
- v1 不做邮箱验证、第三方登录和短信登录；
- 具体的登录接口与字段见冻结的 API 契约（`docs/api/openapi.json`）。

## 本地启动

### Android

用 Android Studio 2025.2.3 打开 `android/` 目录，等待 Gradle Sync，然后运行 `app` 配置。

命令行构建：

```powershell
cd android
.\gradlew.bat assembleDebug
```

### 后端

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
copy .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

访问 `http://127.0.0.1:8000/docs`，健康检查为 `GET /api/v1/health`。

## 当前进度

- [x] 创建仓库并开启 `main` 分支保护
- [x] 团队规范、开发规范和功能规划
- [x] Android 项目骨架，指定版本锁定，本地 Debug 构建通过
- [x] FastAPI 后端骨架、`/api/v1/health` 和基础测试
- [x] GitHub Actions 工作流
- [x] API 契约选型并冻结 `openapi.json` 与样例 JSON（方案 A，2026-12-31）
- [ ] 登录 / 注册接口和客户端登录流程
- [ ] M1–M5 业务功能
- [ ] 5–10 人用户试用与最终 Beta APK

> 当前仓库是 Public。提交前请确认没有 `.env`、API Key、keystore、APK、录音、数据库等敏感或大体积文件。
