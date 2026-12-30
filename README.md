# AI Learning Assistant

> 赛题 1「AI 赋能学习生产力」· 面向移动终端的课堂记录与主动复习应用

把课堂/讲座录音变成**可追溯、可纠错、可复习**的结构化笔记。

## 当前阶段

仓库初始化阶段：团队分工、开发规范和功能规划。Android 客户端、FastAPI 后端和 AI 模块的代码骨架将在后续 PR 中合入。

- 仓库地址：[github.com/hgx555/ai-learning-assistant](https://github.com/hgx555/ai-learning-assistant)
- 仓库 owner：[@hgx555](https://github.com/hgx555)
- 当前可见性：Public
- 默认分支：`main`（已开启分支保护）

## 目标场景

大学生在课堂、讲座和小组学习中使用手机录音、拍课件；课后获得可跳回原始录音/图片的结构化笔记，并通过主动回忆、追问和掌握度报告完成复习。

## 核心闭环

```text
录音/拍照
  → 上传与任务状态
  → 转写/OCR + 结构化笔记
  → 来源时间戳/图片关联
  → 人工纠错
  → 自动出题 → 作答 → AI 反馈/追问
  → 掌握度与复习报告
```

## 技术栈（已冻结）

| 层 | 统一选型 |
|---|---|
| Android | Kotlin 2.4.21 + Jetpack Compose + Material 3 |
| Android 构建 | Android Studio Quail 4 · 2026.1.4 Patch 1；AGP 9.4.1；Gradle 9.6.0；JDK 21 |
| Android SDK | compileSdk 37 / targetSdk 37 / minSdk 26 |
| 客户端架构 | 单个 `:app` 模块 + feature 包；ViewModel + StateFlow + Repository |
| 后端 | Python 3.12.x + FastAPI + Uvicorn + Pydantic 2 + SQLAlchemy 2 |
| 数据 | SQLite + 本地文件存储；客户端 Room + DataStore |
| AI | 后端 Provider 适配层；`AI_PROVIDER=mock` / `real`；API Key 只在后端 |
| CI / 发布 | GitHub Actions；APK 挂 GitHub Release |

版本号、环境准备和约束见 [docs/development.md](docs/development.md)。

## 仓库结构（目标）

```text
ai-learning-assistant/
├─ android/                 # Android Studio 打开此目录；代码骨架后续 PR 合入
│  ├─ app/
│  ├─ gradle/libs.versions.toml
│  └─ gradlew, gradlew.bat, gradle/wrapper/
├─ backend/                 # FastAPI；代码骨架后续 PR 合入
│  ├─ app/
│  ├─ tests/
│  ├─ requirements.txt
│  └─ .env.example
├─ docs/
│  ├─ team.md               # 4 人分工与模块边界
│  ├─ development.md        # 开发环境、分支、PR、CI、契约
│  ├─ features.md           # 功能清单、创新点、3 周排期
│  ├─ api/                  # OpenAPI（后续 PR）
│  └─ contracts/samples/    # JSON 样例（后续 PR）
├─ .github/
│  └─ workflows/ci.yml      # 后续 PR
├─ .gitignore
├─ .editorconfig
├─ .gitattributes
└─ README.md
```

当前先合入文档与仓库配置；代码目录会在后续 PR 中创建，先完成文档与接口契约，再合入 Android 和后端骨架。

## 文档入口

| 文档 | 用途 |
|---|---|
| [docs/team.md](docs/team.md) | 成员、主责/备份、模块边界、沟通与决策 |
| [docs/development.md](docs/development.md) | 环境版本、首次配置、分支保护、PR/CI 流程、接口契约 |
| [docs/features.md](docs/features.md) | P0/P1 功能、创新点、推荐组合和 3 周排期 |

## 协作方式（摘要）

- `main` 已开启保护：只通过 PR 合并，至少 1 人 review，禁止直接 push 和 force push。
- 使用短生命周期分支；合并用 Squash merge，合并后删除分支。
- 每个模块一人主责、一人备份；C 为集成/合并负责人。
- 接口契约以 `docs/api/openapi.json` 与 `docs/contracts/samples/` 为准；先定 JSON，再写代码。
- 先做 `AI_PROVIDER=mock`，再替换为真实模型服务；API Key 不进入仓库。
- 每周五打 tag 并发布 APK 到 GitHub Release。

## 当前进度

- [x] 创建仓库并开启 `main` 分支保护
- [x] 仓库公开，补充团队分工、开发规范、功能规划
- [ ] API 契约与样例 JSON
- [ ] Android 客户端骨架
- [ ] FastAPI 后端骨架与 mock 数据
- [ ] GitHub Actions CI
- [ ] M1–M5 业务功能
- [ ] 5–10 人用户试用与最终 Beta APK

## 规划中的演示路径

```text
录一段 5 分钟模拟讲座
  → 生成结构化笔记
  → 点击笔记跳回原声
  → 修改一处识别错误
  → 做 3 道回忆题，AI 追问并反馈
  → 查看掌握度报告
```

> 当前仓库是 Public。提交前请确认没有 `.env`、API Key、keystore、APK、录音、数据库等敏感或大体积文件。
