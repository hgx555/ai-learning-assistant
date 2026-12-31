# API 契约候选方案

> 项目：寻源：AI智能学习助手  
> 状态：**已选型并冻结（2026-12-31）**：方案 A（资源型 REST + 异步 Job）+ 轻量 Agent 可观测性；契约见 [`openapi.json`](openapi.json)，说明见 [`README.md`](README.md)，决策记录见文末第 7 节  
> 目标：在 2–3 周内支撑“登录 → 课程/讲座 → 录音/拍照 → 可追溯笔记 → 主动回忆 → 掌握度报告”的闭环

## 0. 一眼对比

| 方案 | 核心思路 | 优点 | 主要代价 | 适用情况 |
|---|---|---|---|---|
| A 资源型 REST + Job | 课程、录音、笔记、题目、作答各有资源；耗时任务返回 `job_id` | 边界清晰，适合并行开发，易测试和缓存 | 端点较多 | **推荐**；4 人团队和后续扩展 |
| B Session 聚合 / BFF | 一次课堂是一个 `session`，用 `workspace` 返回聚合状态 | 接口少，首屏快，演示容易 | JSON 大，客户端与聚合结构耦合 | 只求最快跑通 MVP |
| C Agent Run / 事件式 | 前端提交意图，Agent 返回 steps 和 artifacts | 最有 Agent 叙事和可观测性 | 抽象重，查询绕，验收难 | 后期强调 Agent 平台时 |

## 1. 三套方案共同遵守的约定

- 统一前缀：`/api/v1`
- 数据格式：JSON；上传音频/图片使用 `multipart/form-data`
- 鉴权：`Authorization: Bearer <access_token>`
- 时间：统一使用 ISO 8601 字符串（UTC）
- 录音时间戳：毫秒整数 `start_ms` / `end_ms`
- 错误格式：

```json
{
  "code": "AUTH_INVALID_CREDENTIALS",
  "message": "邮箱或密码不正确",
  "details": {}
}
```

### 登录与账号（三套方案共用）

MVP 推荐：**邮箱 + 密码 + JWT**，不做邮箱验证、第三方登录和短信登录。

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/api/v1/auth/register` | 邮箱、密码、显示名；注册成功后返回 token 并自动登录 |
| POST | `/api/v1/auth/login` | 邮箱 + 密码登录 |
| GET | `/api/v1/auth/me` | 获取当前用户 |
| POST | `/api/v1/auth/logout` | 客户端清除 token；服务端返回成功即可 |

登录响应示例：

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer",
  "expires_in": 604800,
  "user": {
    "user_id": "usr_01",
    "email": "student@example.com",
    "display_name": "小寻"
  }
}
```

约定：

- 密码使用 Argon2 或 bcrypt 哈希存储；
- token 建议 7 天有效，v1 不做 refresh token；
- 所有课程、录音、笔记、题目和报告都必须按 `user_id` 隔离；
- 用户不要直接访问别人的资源；返回 401/403，不泄露资源是否存在。

---

## 2. 方案 A：资源型 REST + 异步 Job（稳妥，推荐）

核心思想：每种业务对象都有明确资源；耗时的转写、笔记生成、出题都先返回 `job_id`，客户端轮询。

### 课程与采集

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/courses` | 创建课程/讲座 |
| GET | `/courses` | 当前用户的课程列表 |
| GET | `/courses/{course_id}` | 单个课程详情 |
| PATCH | `/courses/{course_id}` | 修改标题、学科、目标等 |
| DELETE | `/courses/{course_id}` | 删除课程及其数据 |
| POST | `/courses/{course_id}/recordings` | 上传音频，返回 `recording_id` + `job_id` |
| POST | `/courses/{course_id}/slides` | 上传课件/板书照片，返回 `slide_id` + `job_id` |
| GET | `/jobs/{job_id}` | 查询处理状态、进度、错误和输出引用 |

### 笔记与纠错

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/courses/{course_id}/notes` | 获取结构化笔记，含来源 `source_spans` |
| GET | `/notes/{note_id}` | 获取单条笔记和来源 |
| PATCH | `/notes/{note_id}` | 用户修改内容、确认/修正低置信度 |
| POST | `/notes/{note_id}/reprocess` | 可选：纠错后重新整理该条笔记 |

### 出题、作答与掌握度

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/courses/{course_id}/quizzes` | 生成/获取一组题目；长任务返回 `job_id` |
| GET | `/quizzes/{quiz_id}` | 获取题目列表 |
| POST | `/questions/{question_id}/attempts` | 提交作答，返回评分、反馈和下一步 |
| POST | `/attempts/{attempt_id}/follow-up` | 苏格拉底式追问的下一轮 |
| GET | `/courses/{course_id}/mastery` | 知识点掌握度 |
| GET | `/courses/{course_id}/report` | 学习报告 |

### 优点

- 资源边界清楚，客户端接口稳定；
- 适合 4 人并行开发：客户端、后端、AI 内容、AI 教练可以分别实现；
- 支持缓存、重试和局部更新；
- 页面不需要一次传输整个课程的全部数据。

### 缺点

- 端点和 DTO 数量较多；
- 首屏可能发起多次请求；
- 需要客户端/后端都认真管理 job 状态。

---

## 3. 方案 B：Session 聚合 / BFF（最快，适合 3 周 MVP）

核心思想：把“一次课堂/一场讲座”当作一个 `session`，减少接口数量，客户端直接拿聚合状态。

### 接口

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/sessions` | 创建一次课堂/讲座 |
| GET | `/sessions` | 我的课堂列表 |
| POST | `/sessions/{session_id}/audio` | 上传音频，自动触发处理 |
| POST | `/sessions/{session_id}/slides` | 上传课件/板书照片 |
| POST | `/sessions/{session_id}/process` | 触发完整处理流程（可重复调用） |
| GET | `/sessions/{session_id}/workspace` | 聚合获取：转录、笔记、题目、掌握度摘要 |
| PATCH | `/sessions/{session_id}/notes/{note_id}` | 人工纠错 |
| POST | `/sessions/{session_id}/quiz` | 生成/刷新题目 |
| POST | `/sessions/{session_id}/answers` | 提交答案并获取反馈 |
| POST | `/sessions/{session_id}/follow-ups` | 继续追问 |
| GET | `/sessions/{session_id}/report` | 报告 |

### 优点

- 接口少、客户端联调快；
- 首屏一次拿到 context，演示稳定；
- 适合一个人快速打通端到端。

### 缺点

- `workspace` 可能很大，加载慢、缓存难；
- 客户端和聚合 JSON 耦合，后续改字段影响面大；
- 多人并行时，客户端容易等后端“大而全”的接口。

---

## 4. 方案 C：Agent Run / 事件式（最有“智能体”感，但风险高）

核心思想：前端把目标交给 Agent，Agent 返回执行步骤和产物；资源查询只保留最小集合。

### 接口

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/auth/*` | 同方案 A 的登录接口 |
| POST | `/courses` | 创建课程 |
| POST | `/courses/{course_id}/media` | 上传音频/图片 |
| POST | `/agent/runs` | 创建任务：`process_lecture` / `generate_quiz` / `tutor` / `review_plan` |
| GET | `/agent/runs/{run_id}` | 状态、steps、artifacts、是否需要用户确认 |
| POST | `/agent/runs/{run_id}/confirm` | 用户确认下一步 |
| POST | `/agent/runs/{run_id}/cancel` | 取消任务 |
| GET | `/artifacts/{artifact_id}` | 取 notes / quiz / feedback / mastery 等产物 |

`POST /agent/runs` 示例：

```json
{
  "intent": "generate_quiz",
  "course_id": "course_01",
  "note_ids": ["note_01", "note_02"],
  "options": {
    "count": 5,
    "difficulty": "medium"
  }
}
```

### 优点

- 最贴近“Agent + 工具调用 + 人类确认”的叙事；
- 执行日志天然可展示；
- 后续容易增加更多意图。

### 缺点

- 所有查询都经过 run 很绕；
- 任务状态、权限、产物和版本管理都更复杂；
- 2–3 周内容易做成“看起来很 Agent，实际很难验收”；
- 客户端更难做缓存和局部刷新。

---

## 5. 推荐结论

**推荐方案 A，加上轻量 Agent 可观测性。**

- 登录、课程、录音、笔记、题目、作答、报告使用普通 REST；
- 耗时任务统一走 `job_id`；
- 每个生成任务额外返回 `agent_run_id`，`GET /jobs/{job_id}` 可包含 `steps`（工具调用、来源、状态），用于展示 AI 贡献和人类确认；
- 首屏如果请求太多，再额外提供一个只读的 `GET /courses/{course_id}/overview` 聚合端点，而不是把整个 API 都变成聚合接口。

方案 B 适合只求最快演示；方案 C 适合后期强调 Agent 平台；当前 2–3 周比赛建议先用 A 的清晰边界，保留 C 的展示层。

## 6. 需要你拍板的 6 个问题

1. **登录标识**：用邮箱 + 密码，还是用户名 + 密码？（我推荐邮箱）
2. **注册后是否自动登录**：推荐自动登录，少一步操作。
3. **token 生命周期**：推荐 7 天 access token，v1 不做 refresh token。
4. **课程与录音关系**：一个课程可以有多段录音/照片，还是每次录音就是一个 session？
5. **Photo 处理方式**：课件页单独上传，还是和录音一起作为一个任务？
6. **出题是否异步**：推荐异步返回 `job_id`，否则接口容易超时。

如果你确认“方案 A + 邮箱登录 + 自动登录 + 7 天 token + 一门课多段录音 + 课件单独上传 + 出题异步”，就直接按这组选择生成 `docs/api/openapi.json` 和 4 份样例 JSON。

---

## 7. 已确认决策（2026-12-31）

| 问题 | 决策 |
|---|---|
| 登录标识 | 邮箱 + 密码 |
| 注册后自动登录 | 是（`201` 返回 token） |
| token 生命周期 | 7 天 access token（`expires_in = 604800`），v1 不做 refresh token |
| 课程与录音关系 | 一门课多段录音 + 多张课件（1:N） |
| Photo 处理方式 | 课件单独上传、单独 OCR 任务 |
| 出题是否异步 | 是（`202` + `quiz_id` + `job_id`） |

补充约定：

- 采用方案 A + 轻量 Agent 可观测性：`Job` 带 `agent_run_id` 与 `steps`，另有 `GET /agent/runs/{agent_run_id}`；
- 每条录音生成 1 条 `Note`（含多个 section）；`PATCH /notes/{note_id}` 整体替换 sections 并支持 `base_version` 乐观锁；
- 掌握度只由首次作答（`is_retry=false`）与用户确认驱动，重答/追问不改分；
- 学习时长 = 录音总时长 + 学习会话上报时长（`POST /courses/{course_id}/study-sessions`）；
- P1 检索 `GET /search`、导出 `POST /courses/{course_id}/exports` 已一并写入契约并标注 `x-priority: P1`；
- 字段级说明、校验规则与样例索引见 [README.md](README.md)。
