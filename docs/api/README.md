# API 契约 v1（已冻结）

> 项目：寻源 · AI 智能学习助手  
> 冻结日期：2026-12-31  
> 唯一依据：[`openapi.json`](openapi.json) + [`docs/contracts/samples/`](../contracts/samples/)  
> 选型记录：[`contract-options.md`](contract-options.md)（方案 A）

客户端的 DTO、后端的 Pydantic Schema / 路由、以及 Mock 数据，都必须与 `openapi.json` 和样例 JSON 保持一致。字段名以本目录为准，**不允许“先跑起来再改字段”**。

## 1. 已确认的选型决策

| 问题 | 结论 |
|---|---|
| 登录标识 | **邮箱 + 密码**（密码用 Argon2 或 bcrypt 哈希存储） |
| 注册后自动登录 | **是**：`POST /auth/register` 返回 `201` + token |
| token 生命周期 | **7 天 access token**（`expires_in = 604800`），v1 不做 refresh token |
| 课程与录音关系 | **一门课 1:N** 多段录音 + 多张课件（`recordings_count` / `slides_count`） |
| 课件处理方式 | **单独上传**（`POST /courses/{id}/slides`）、单独 OCR 任务，不随录音捆绑 |
| 出题是否异步 | **是**：`POST /courses/{id}/quizzes` 返回 `202` + `quiz_id` + `job_id` |
| 架构方案 | **方案 A 资源型 REST + 异步 Job**，加轻量 Agent 可观测性（`agent_run_id` + `steps`） |
| 笔记粒度 | **每条录音生成 1 条 Note**（含多个 section）；支持 PATCH 人工纠错与低置信度确认 |
| 掌握度驱动 | 仅**首次作答**（`is_retry=false`）与**用户确认**改变分数；重答/追问只记依据不改分 |
| P1 接口 | 检索 `GET /search`、导出 `POST /courses/{id}/exports` 已写入契约并标注 `x-priority: P1` |

## 2. 通用约定

- **前缀**：所有接口 `/api/v1`（下表中的路径省略前缀）。
- **Base URL**：本机 `http://127.0.0.1:8000`；Android 模拟器 `http://10.0.2.2:8000`；真机用电脑局域网 IP。通过 `BuildConfig` / `local.properties` 配置，不写进公共代码。
- **鉴权**：除 `/health`、`/auth/register`、`/auth/login` 外，全部需要 `Authorization: Bearer <access_token>`。所有资源按 `user_id` 隔离；访问他人资源返回 `404`（不泄露是否存在）。
- **内容类型**：JSON（UTF-8）；上传使用 `multipart/form-data`。
- **时间**：ISO 8601 UTC 字符串（`2026-12-31T08:00:00Z`）；录音位置用毫秒整数 `start_ms` / `end_ms` / `position_ms`。
- **ID 前缀**：`usr_` 用户、`course_` 课程、`rec_` 录音、`slide_` 课件、`note_` 笔记、`sec_` 笔记段、`quiz_` 题组、`q_` 题目、`att_` 作答、`fu_` 追问、`job_` 任务、`run_` Agent 执行、`step_` 步骤、`marker_` 标记、`kp_` 知识点、`mev_` 掌握度依据、`ss_` 学习会话、`exp_` 导出。
- **错误格式**：统一 `{ "code": "...", "message": "...", "details": {} }`。

| HTTP | 典型 code | 场景 |
|---|---|---|
| 400 | `BAD_REQUEST` | 请求格式错误 |
| 401 | `AUTH_INVALID_CREDENTIALS` / `AUTH_UNAUTHORIZED` | 登录失败 / 未登录或 token 过期 |
| 403 | `CONSENT_REQUIRED` / `FORBIDDEN` | 隐私授权已撤回 / 无权限 |
| 404 | `NOT_FOUND` | 资源不存在（含他人资源） |
| 409 | `AUTH_EMAIL_EXISTS` / `VERSION_CONFLICT` / `JOB_NOT_RETRYABLE` / `TRANSCRIPT_NOT_READY` / `FOLLOW_UP_FINISHED` / `DUPLICATE_ATTEMPT` | 状态或版本冲突 |
| 413 | `FILE_TOO_LARGE` | 上传文件过大 |
| 415 | `UNSUPPORTED_MEDIA_TYPE` | 不支持的文件类型 |
| 422 | `VALIDATION_ERROR` | 字段校验失败（`details` 给出字段错误） |
| 429 | `RATE_LIMITED` | 触发限流 |
| 502 | `AI_PROVIDER_ERROR` | 上游 AI 服务错误 |
| 500 | `INTERNAL_ERROR` | 未预期错误 |

- **幂等**：`POST /questions/{id}/attempts` 支持 `client_attempt_id`；重复提交返回同一个 `attempt`，不重复计分。
- **列表**：MVP 列表接口不分页；`GET /jobs`、`GET /search` 支持 `limit`。

## 3. 异步任务（Job）与 Agent 日志

返回 `202` 的接口：

| 接口 | 返回 |
|---|---|
| `POST /courses/{course_id}/recordings` | `RecordingUploadResponse`（`recording` + `job`，job 类型 `process_recording`） |
| `POST /courses/{course_id}/slides` | `SlideUploadResponse`（`slide` + `job`，job 类型 `process_slide`） |
| `POST /courses/{course_id}/quizzes` | `QuizAccepted`（`quiz_id` + `job`，job 类型 `generate_quiz`） |
| `POST /recordings/{id}/transcribe` | `Job`（`transcribe`） |
| `POST /slides/{id}/ocr` | `Job`（`process_slide`） |
| `POST /notes/{id}/reprocess` | `Job`（`generate_notes`） |
| `POST /recordings/{id}/markers` | `MarkerAccepted`（`marker` + `job`，job 类型 `generate_makeup_card`） |

客户端流程：

1. 调接口拿到 `job_id`（或 `job.job_id`）；
2. 轮询 `GET /jobs/{job_id}`（建议 1–2 秒一次，连续两次无变化可退避到 5 秒），直到 `status` 为 `succeeded` 或 `failed`；
3. `succeeded` 时从 `result` 取产物 ID（`note_id` / `quiz_id` / `slide_id` / `marker_id`）；
4. `failed` 时展示 `error_message`；`retryable=true` 时可调用 `POST /jobs/{job_id}/retry`，服务端**创建并返回新的 Job（新 `job_id`）**，客户端改轮询新 ID；
5. `GET /jobs/{job_id}` 返回的 `steps`（或 `GET /agent/runs/{agent_run_id}`）就是 Agent 执行日志：每步有 `tool`（`asr/ocr/llm/retrieval/validator/mastery`）、`status`、`input_summary`、`output_summary`、`duration_ms`、`source_spans`、`error_message`，客户端日志页直接展示，不隐藏处理过程。

## 4. 来源追溯与“可信”规则

**SourceSpan**

- 音频：`{ "source_type": "audio", "recording_id": "rec_...", "start_ms": 4200, "end_ms": 9800, "segment_ids": ["seg_0002"], "quote": "..." }`
- 课件：`{ "source_type": "slide", "slide_id": "slide_...", "quote": "..." }`

**服务端校验（必须实现）**

- `segment_ids` 必须真实存在于该录音的转写段落中；`start_ms/end_ms` 必须落在这些段落范围内；
- 校验不通过的 span 直接丢弃，不返回给客户端；若一个 section 最终没有任何有效来源，返回 `source_spans: []` 且 `is_ai_inferred: true`（客户端展示“AI 推断”标签）；
- 笔记、题目、补课卡、问答引用都遵守同一规则；客户端点击来源跳回录音时间或图片。

**评分证据不伪造（功能 13）**

- `AttemptFeedback.evidence_quotes` 中 `from = "user_answer"` 的 `quote` 必须是用户 `answer_text` 的归一化子串（去多余空白后匹配），由服务端校验；`from = "source_span"` 必须带有效的 `source_span`；
- 校验失败的引文丢弃；若没有任何有效引文，返回 `evidence_quotes: []`、`confidence` 低、`needs_user_confirmation: true`，客户端提示“需人工确认”；
- 不得为了凑分生成不存在的依据。

**掌握度规则（v1 确定性、可解释）**

| 事件 | score | status |
|---|---|---|
| 无任何依据 | 0 | `not_started` |
| 首次作答（`is_retry=false`） | `attempt.score` | `< 60` → `needs_review`；`60–79` → `learning`；`≥ 80` → `mastered` |
| 重答（`is_retry=true`）/ 追问 | 不变 | 不变（只记 `retry` 依据） |
| 用户确认 `high` | `max(score, 80)` | `mastered` |
| 用户确认 `medium` | `max(score, 60)` | `learning` |
| 用户确认 `low` | `min(score, 39)` | `needs_review` |

- 每条依据可通过 `GET /courses/{course_id}/mastery/{knowledge_point_id}/evidence` 查看；`GET /courses/{course_id}/mastery` 返回每个知识点的状态与 `evidence_count`；
- 待复习队列 `GET /courses/{course_id}/review-queue`：包含 `needs_review`、`learning` 中低分知识点、用户标记项，按 `priority` 降序；
- 报告里的 `correct_rate` 用**首次作答**计算（`score ≥ 60` 记为正确），无作答时为 `null`。

**学习报告数字口径（功能 17）**

- `study_duration_ms` = 录音总时长（`recording_duration_ms`）+ 学习会话时长（客户端通过 `POST /courses/{course_id}/study-sessions` 上报的 `duration_ms` 之和）；
- `note_count`、`question_count`、`attempt_count`、`mastery_summary`、`due_review_points` 全部由数据库聚合，不使用 Mock 数字；示例/演示数据必须在界面上明确标注。

**隐私授权（功能 2 / 18）**

- 首次使用先 `PUT /me/consent`（含 `consent_version` 与四个 scope）；未同意时上传与 AI 处理返回 `403 CONSENT_REQUIRED`；
- `DELETE /me/consent` 撤回后，服务端停止新的转写/OCR/出题等 AI 处理，再次采集前必须重新同意；
- `DELETE /me/data` 清空当前用户全部服务端数据；客户端另提供“清空本地数据”。

## 5. 端点总表（42 个路径 / 57 个操作）

| 模块 | 端点 | 说明 | 优先级 |
|---|---|---|---|
| 系统 | `GET /health` | 服务与 AI Provider 状态 | P0 |
| 认证 | `POST /auth/register`、`POST /auth/login`、`POST /auth/logout`、`GET /auth/me` | 注册自动登录、登录、退出、当前用户 | P0 |
| 账户/隐私 | `GET/PUT/DELETE /me/consent`、`DELETE /me/data`、`GET /me/continue` | 授权、撤回、清空服务端数据、断点续接 | P0 |
| 课程 | `GET/POST /courses`、`GET/PATCH/DELETE /courses/{course_id}` | 课程/讲座 CRUD，列表含录音/照片数量 | P0 |
| 录音 | `GET/POST /courses/{course_id}/recordings`、`GET/DELETE /recordings/{recording_id}`、`GET /recordings/{recording_id}/transcript`、`POST /recordings/{recording_id}/transcribe` | 上传（202 Job）、转写段落与时间戳、重新转写 | P0 |
| 课件 | `GET/POST /courses/{course_id}/slides`、`GET/DELETE /slides/{slide_id}`、`POST /slides/{slide_id}/ocr` | 单独上传、OCR 任务、重拍/删除 | P1（OCR）/ P0（上传删除） |
| 任务/Agent | `GET /jobs/{job_id}`、`GET /jobs`、`POST /jobs/{job_id}/retry`、`GET /agent/runs/{agent_run_id}` | 任务状态、步骤日志、失败重试 | P0 |
| 笔记 | `GET /courses/{course_id}/notes`、`GET/PATCH/DELETE /notes/{note_id}`、`POST /notes/{note_id}/sections/{section_id}/confirm`、`POST /notes/{note_id}/reprocess` | 结构化笔记、来源追溯、人工纠错、低置信确认 | P0 |
| 复习 | `GET/POST /courses/{course_id}/quizzes`、`GET /quizzes/{quiz_id}`、`PATCH/DELETE /questions/{question_id}`、`GET/POST /questions/{question_id}/attempts`、`POST /attempts/{attempt_id}/follow-up`、`GET /attempts/{attempt_id}/follow-ups` | 异步出题、改题、作答评分、苏格拉底追问 | P0 |
| 掌握度 | `GET /courses/{course_id}/mastery`、`GET /courses/{course_id}/mastery/{knowledge_point_id}/evidence`、`POST /knowledge-points/{knowledge_point_id}/confirm`、`GET /courses/{course_id}/review-queue` | 知识点状态、依据、用户确认、待复习清单 | P0 |
| 报告 | `POST /courses/{course_id}/study-sessions`、`GET /courses/{course_id}/report` | 学习会话上报、学习报告 | P0 |
| 没听懂 | `GET/POST /recordings/{recording_id}/markers`、`GET /markers/{marker_id}` | 时间点标记 + 补课卡（202 Job） | 创新点 #1 |
| 助手 | `POST /qa/ask`、`GET /search`、`POST /courses/{course_id}/exports` | 语音问答/找笔记（文本）、检索、导出 | P0（问答）/ P1（检索、导出） |

## 6. 样例文件索引（`docs/contracts/samples/`）

| 文件 | 对应 Schema | 用途 |
|---|---|---|
| `auth_response.json` | `AuthResponse` | 注册/登录响应 |
| `consent.json` | `Consent` | 隐私授权状态 |
| `course.json` | `Course` | 课程对象（含 counts） |
| `transcript.json` | `Transcript` | 带时间戳/置信度/噪声标记的转写（含低置信段） |
| `note.json` | `Note` | 结构化笔记：大纲/要点/术语/例子/疑问/总结 + 来源 + AI 推断段 |
| `question.json` | `Question` | 单选题（含选项、答案、来源、难度） |
| `attempt_feedback.json` | `Attempt` | 作答评分、遗漏点、提示、证据引文、掌握度更新 |
| `follow_up.json` | `FollowUpTurn` | 苏格拉底追问一轮 |
| `mastery_report.json` | `MasteryReport` | 知识点掌握度 + 待复习项 |
| `study_report.json` | `StudyReport` | 学习报告 |
| `job_status.json` | `Job` | 成功任务（含 4 个 Agent steps） |
| `job_status_failed.json` | `Job` | 失败任务（可重试，含失败步骤日志） |
| `marker.json` | `Marker` | “没听懂”标记 + 补课卡（含 2 道检查题） |
| `qa_answer.json` | `QaAnswer` | 带引用的问答回答 |
| `continue_state.json` | `ContinueState` | 断点续接状态 |
| `error.json` | `Error` | 统一错误格式 |

Mock 数据可以直接复用这些样例（字段完整、带来源），保证 `AI_PROVIDER=mock` 时客户端仍能跑通全流程。

## 7. 实现顺序建议（按契约）

1. 认证与用户（`/auth/*`）→ 2. 课程 CRUD（`/courses`）→ 3. 上传 + Job 状态机 + 转写（recordings、jobs）→
4. 结构化笔记 + 来源校验（notes）→ 5. 出题 + 作答评分 + 证据校验（quizzes、attempts）→
6. 掌握度 + 复习队列 + 报告（mastery、report）→ 7. 没听懂标记 + 补课卡（markers）→
8. 问答（`/qa/ask`）→ 9. P1：OCR、搜索、导出。

## 8. 变更流程

修改字段或端点时：改 `openapi.json` 和 `docs/contracts/samples/` → 同步客户端 DTO 与后端 Schema → PR 描述勾选“是，已同步契约” → 群里通知全员 → 再合并。禁止为了“先跑起来”私自改 JSON 字段名。
