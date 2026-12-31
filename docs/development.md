# 开发环境与 GitHub 协作规范

> 适用范围：Android 客户端 + FastAPI 后端 + AI 服务  
> 版本基线核对日期：2026-12-31  
> 当前仓库：Public；`main` 已开启分支保护  
> 当前阶段：启动阶段由仓库 owner 先行；A/B/C/D 为后续分工代号

## 0. 核心原则

- `main` 始终可运行、可演示；
- 接口契约先行：先定 JSON，再写客户端和后端；
- 小步提交、短分支、频繁 PR；不要各自开长期分支到最后再合并；
- 每个模块一人主责、一人备份；
- 每周产出可安装 APK；第 3 周冻结功能；
- 产品需要登录；MVP 推荐邮箱 + 密码 + JWT，具体以 API 契约选型为准；
- API Key、用户录音和隐私数据不进仓库、不进 APK。

## 1. 统一技术栈与版本基线

四个人必须使用完全一致的 Android 工具链。第一次创建项目后将实际版本写入 `gradle/libs.versions.toml` 并提交；**赛程中不再升级**。

| 类别 | 统一选择 | 版本 / 参数 | 说明 |
|---|---|---|---|
| Android IDE | Android Studio Otter 3 Feature Drop | 2025.2.3（AI-252.28238.7.2523.14688667） | 本机已安装；不单独升级 |
| Android 语言 | Kotlin | 2.2.10（AGP 9 内置 Kotlin） | 业务代码统一 Kotlin，不混写 Java；只应用 Compose 编译器插件 2.2.10 |
| UI | Jetpack Compose + Material 3 | Compose BOM 2025.12.01；activity-compose 1.13.1 | 单 Activity；不新建 XML 布局 |
| 构建 | AGP + Gradle | AGP 9.0.0；Gradle 9.1.0 | 以 Gradle Wrapper 固定，不使用本机 gradle |
| JDK | JDK 21 | Android Studio JBR 21.0.8 / 系统 JDK 21.0.12.1 | Java/Kotlin target 17；全员 Gradle JDK 设为 21 |
| Android SDK | compileSdk 36 / targetSdk 36 / minSdk 26 | API 36 | 本机 SDK 位于 `D:\Android\Sdk`；真机 Android 8.0+ |
| 客户端架构 | 单个 `:app` 模块 + package 分层 | Compose + ViewModel + StateFlow + Repository | 不拆 Gradle 多模块；不引入 Hilt/Dagger，使用手动 `AppContainer` |
| 本地与网络 | Room + DataStore；Retrofit + OkHttp + kotlinx.serialization | 版本由 `libs.versions.toml` 锁定 | 禁止 dynamic version、“+”、“SNAPSHOT” |
| 后端 | Python + FastAPI | Python 3.12.x；FastAPI 0.170.7；Uvicorn 0.58.0；Pydantic Settings 2.16.4 | 当前只有基础骨架；SQLite / SQLAlchemy 后续接入 |
| 后台任务 | FastAPI BackgroundTasks + 任务表（后续） | `queued` / `processing` / `succeeded` / `failed` | 不引入 Celery / Redis / Docker |
| AI 接入 | 后端 Provider 适配层 | `AI_PROVIDER=mock`（默认）；`real` 后续接入 | LLM/ASR 外部服务；Key 只在后端 `.env` |
| 仓库与协作 | GitHub Monorepo | `main` + 短功能分支 + PR + CI | 一个仓库包含 `android/`、`backend/`、`docs/` |

**版本锁定说明**：本机已安装 Android Studio 2025.2.3、JDK 21 和 Android SDK API 36，因此没有升级到 Quail 4 / API 37。AGP 9.0 起 Kotlin 支持内置，不再应用 `org.jetbrains.kotlin.android`，只应用 `org.jetbrains.kotlin.plugin.compose`（2.2.10）。Compose BOM 2025.12.01 与 compileSdk 36 对齐，赛程中不要升级。

版本来源：

- [Android Studio releases](https://developer.android.com/studio/releases)
- [Android Gradle Plugin 9.0 release notes](https://developer.android.com/build/releases/agp-9-0-0-release-notes)
- [Kotlin releases](https://kotlinlang.org/docs/releases.html)
- [Jetpack Compose setup and dependencies](https://developer.android.com/develop/ui/compose/setup-compose-dependencies-and-compiler)

## 2. 第一次环境准备

### 2.1 Android 客户端（当前由 owner 先跑通，后续所有成员都要会跑）

1. 使用本机已安装的 **Android Studio Otter 3 Feature Drop 2025.2.3**，赛程中不升级；
2. `Settings → Build, Execution, Deployment → Build Tools → Gradle → Gradle JDK` 选择 **Embedded JDK 21**；
3. SDK Manager 已安装 **Android SDK Platform 36**；Build Tools 使用 AGP 默认版本，不要手工修改；
4. 用 Android Studio 打开仓库里的 `android/` 目录，不要打开仓库根目录；
5. 等待 Gradle Sync 完成，执行：

```powershell
.\gradlew.bat assembleDebug
```

macOS / Linux 使用：

```bash
./gradlew assembleDebug
```

6. 连接一台 Android 8.0+ 真机，或创建 API 36 模拟器；录音、相机、麦克风优先用真机验证。

### 2.2 后端（当前由 owner 先跑通，后续后端成员必须会跑，客户端成员也要能启动 mock 模式）

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
copy .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

macOS / Linux 的激活和复制命令：

```bash
source .venv/bin/activate
cp .env.example .env
```

验证：

- 访问 `http://127.0.0.1:8000/docs` 和 `GET http://127.0.0.1:8000/api/v1/health`；
- 先用 `AI_PROVIDER=mock` 跑通，再接真实模型服务；
- 模拟器访问后端用 `http://10.0.2.2:8000`；
- 真机访问电脑局域网 IP；Base URL 通过 `BuildConfig` 或 `local.properties` 配置，不提交到仓库。

### 2.3 提交前必须确认的文件边界

以下内容不进入 Git：

```text
.env
.env.*（.env.example 要提交）
local.properties
*.keystore / *.jks
.idea/
.gradle/
build/
.venv/
*.apk / *.aab
uploads/
backend/data/*.db
```

## 3. 仓库结构

当前仓库已包含 Android 骨架、后端骨架和 CI 工作流；业务目录按以下结构继续扩展：

```text
ai-learning-assistant/
├─ android/                                   # Android Studio 打开此目录
│  ├─ app/src/main/java/com/hgx555/xunyuan/
│  │  ├─ MainActivity.kt
│  │  └─ ui/                                  # 当前入口；后续扩展 app/core/feature 包
│  ├─ gradle/libs.versions.toml               # 唯一依赖版本来源
│  └─ gradlew, gradlew.bat, gradle/wrapper/
├─ backend/
│  ├─ app/
│  │  ├─ main.py                              # FastAPI 入口
│  │  ├─ api/v1/                              # 路由
│  │  ├─ core/                                # 配置
│  │  ├─ schemas/                             # Pydantic 模型
│  │  └─ services/ai/                         # AI Provider 接口与 mock
│  ├─ tests/
│  ├─ requirements.txt
│  ├─ requirements-dev.txt
│  ├─ .env.example
│  ├─ data/                                   # SQLite（不提交）
│  └─ uploads/                                # 录音/图片（不提交）
├─ docs/
│  ├─ api/contract-options.md                 # 3 套 API 草案与选型记录
│  ├─ api/README.md                           # 契约说明、校验规则与决策
│  ├─ api/openapi.json                        # 已冻结的 API 契约
│  ├─ contracts/samples/                      # 样例 JSON
│  ├─ team.md
│  ├─ development.md
│  └─ features.md
├─ .github/workflows/ci.yml
├─ .github/pull_request_template.md
├─ .gitignore / .editorconfig / .gitattributes
└─ README.md
```

约定：

- 一个 Monorepo；客户端和后端可在同一个 PR 中一起改，接口变更不会漏；
- Android 先做单 `:app` 模块，功能用 package 分开；
- 包名统一为 `com.hgx555.xunyuan`，确定后不再修改；根 Gradle 项目名为 `Xunyuan`；
- 源码路径和文件名使用英文/拼音，不使用中文文件名；
- `docs/api/openapi.json` 和 `docs/contracts/samples/` 是接口拼接的唯一依据（2026-12-31 已冻结，方案 A）。

## 4. GitHub 协作流程

### 4.1 main 分支保护

当前仓库为 Public，`main` 已开启经典分支保护。至少保持：

- Require a pull request before merging；
- Required approvals = 1；
- 禁止直接 push 和 force push；
- 禁止删除 `main`；
- `.github/workflows/ci.yml` 已加入；首次成功运行后，在分支保护中勾选 `android-build` 和 `backend-test`。

如果未来把仓库改为 Private，需要 owner 有 GitHub Pro（或通过 GitHub Education 获得 Pro），否则私有仓库的分支保护无法生效。改为 Private 前必须先确认这一点。

### 4.2 分支命名

```text
docs/bootstrap
feat/m1-capture
feat/m2-notes
feat/m3-jobs
feat/m4-notes-ai
feat/m5-tutor
fix/notes-crash
chore/ci
release/week1-beta
```

### 4.3 单次改动流程

```powershell
git switch main
git pull
git switch -c feat/m1-capture

# 编码、自测

git add .
git commit -m "feat(capture): add pause and resume recording"
git push -u origin feat/m1-capture
```

然后在 GitHub 开 PR：

- 至少 1 人 review；
- 涉及接口契约、数据库字段或跨模块行为的 PR，在群里 @ 全员；
- 使用 Squash merge；PR 合并后删除分支；
- 所有人回到 `main` 重新拉取。

### 4.4 PR 要求

- 一个 PR 只做一件事，尽量控制在 400–600 行以内；
- 大功能拆成“骨架 / 接口 / UI / 测试”几个 PR；
- PR 描述写清：改了什么、怎么自测、截图或 curl 证据、影响哪些模块、有没有改契约；
- CI 失败、APK 构建失败时不得合并；
- 功能分支不超过 2–3 天；做不完就开 Draft PR，先把接口和骨架合进去。

### 4.5 CI 与发布

GitHub Actions 工作流位于 `.github/workflows/ci.yml`，在 PR 和 push `main` 时跑：

- `backend-test`：Python 3.12，安装依赖并执行测试；
- `android-build`：JDK 21、Android SDK 36，执行 `./gradlew assembleDebug`，上传 APK artifact。

发布规则：

- 每周五打 tag：`v0.1.0-w1`、`v0.2.0-w2`；最终 `v1.0.0-beta`；
- APK 挂到 GitHub Release，不靠聊天软件反复传文件；
- 对外分发 APK 使用统一的 release keystore 签名；keystore 和密码不进仓库，放 GitHub Secrets 或固定一台机器打包。

## 5. 接口契约

所有接口使用 `/api/v1` 前缀。API 契约已于 2026-12-31 冻结（方案 A：资源型 REST + 异步 Job + 轻量 Agent 可观测性，选型记录见 `docs/api/contract-options.md`，说明见 `docs/api/README.md`）；客户端和后端都只认 `docs/api/openapi.json` 与 `docs/contracts/samples/` 里的字段。

| 对象 | 关键字段 | 用途 |
|---|---|---|
| User | `user_id, email, display_name` | 账户、登录与数据归属 |
| Job / Task | `job_id, status, error_code, result` | 异步入队、进度查询、失败重试 |
| Recording | `recording_id, course_id, media_type, status` | 录音/照片任务，绑定课程 |
| TranscriptSegment | `segment_id, recording_id, start_ms, end_ms, text, confidence` | 转写段落与时间戳 |
| Note | `note_id, title, content, source_spans, is_ai_generated, confidence` | 结构化笔记，必须可回跳来源 |
| Question | `question_id, knowledge_point_id, type, stem, options, answer, source_spans` | 自动出题/闪卡 |
| Attempt | `attempt_id, question_id, answer, feedback, mastery` | 作答结果、评分、掌握度更新 |

约定：

- 至少准备 4 份 JSON 样例：任务状态、结构化笔记、题目、作答反馈；
- 后端提供 `AI_PROVIDER=mock`：返回固定、可重复、带来源的笔记/题目，客户端先用 mock 开发；
- AI 输出必须带 `source_spans`（录音时间区间或图片 ID）、`confidence` / low-confidence 标记、`is_ai_generated`；
- 接口变更流程：改 `openapi.json` 和 samples → 同步客户端 DTO → PR 描述标注 → 群里通知 → 再合并；
- Base URL 通过 `BuildConfig` 或 `local.properties` 配置，电脑 IP 不写进公共代码。

## 6. 集成节点

| 时间 | 必须达到的集成状态 | 验收 |
|---|---|---|
| 启动完成 | 版本锁定、API 契约选择、Android/后端骨架、CI 首次运行 | 仓库可克隆，CI 可跑 |
| 第 1 周中 | 客户端录音/拍照 → 上传 → 后端返回 mock 任务状态；APK 可安装 | A/C 演示 |
| 第 1 周末 | 真实 60–120 秒音频 → 转写 → 带时间戳笔记；来源可回跳 | A/B/C/D 本地跑通 |
| 第 2 周中 | 真实笔记 → 出题 → 作答 → 评分/追问；全链路联调 | 四人均可走通 |
| 第 2 周末 | 5 分钟完整演示路径 + 掌握度报告；`main` 可构建、可演示 | 全员确认，打 tag `v0.2.0-w2` |
| 第 3 周中 | 功能冻结；只允许 bug fix、隐私、打包、演示相关修改 | C 把关，不再加功能 |
| 第 3 周末 | 5–10 人试用反馈、最终 APK、演示视频、隐私检查 | 打 tag `v1.0.0-beta`，挂 Release |

**红线**：最晚第 2 周末必须跑通全链路。第 3 周才开始合并接口，基本来不及修。

## 7. 代码/配置 PR 合并前检查清单

文档 PR 可按实际情况简化 APK 检查；涉及代码和构建配置时必须逐项确认。

- [ ] 基于最新 `main`；CI 通过；APK 能装到至少一台真机；
- [ ] 自测正常路径，并至少验证一个失败路径（网络失败、空数据、识别失败、重复提交之一）；
- [ ] 没有提交 `.env`、API Key、`local.properties`、APK、录音、数据库、keystore；
- [ ] 如果改了接口：`openapi.json`、samples、客户端 DTO 同步更新，并通知全员；
- [ ] PR 描述里有截图/录屏或 curl 输出，reviewer 能复现；
- [ ] 没有顺带升级 Gradle/AGP/Kotlin/Android Studio。

## 8. 最终交付前检查清单

- [ ] 干净环境可以按 README 从零启动后端并构建 APK；
- [ ] 一台全新安装的手机可以安装最终 APK，完成“录音 → 笔记 → 复习”的演示路径；
- [ ] 5–10 名同学真实试用，保留至少 3 条可引用的反馈/观察；
- [ ] 隐私授权、删除数据、关闭提醒、AI 生成标识、来源可追溯都可演示；
- [ ] AI 贡献说明写清：自研 Agent 编排/工具调用/来源对齐/掌握度；复用的模型、ASR、OCR 明确列出。

## 9. 禁止事项

- 不直接 push `main`，不 force push，不 reset 掉别人的提交；
- 不让一个功能分支长期存在两周再合并；
- 不提交 `.env`、API Key、本地数据库、录音上传、APK、keystore；
- 不在赛程中升级 Android Studio / AGP / Gradle / Kotlin；
- 不为“先跑起来”改 JSON 字段名；接口变更必须走契约流程；
- 不把调用大模型写成“自研模型”；自研边界按实际写清楚。
