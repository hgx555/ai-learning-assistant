# 团队分工与协作约定

> 本文件是团队分工与模块边界的唯一来源。人员、主责或协作方式变化时，请通过 PR 修改本文件，并在群内同步。
>
> **提交本 PR 前，请把下表中的“待填写”替换为实际成员姓名和 GitHub 用户名。**

## 1. 成员与账号

| 代号 | 成员 | GitHub | 第一主责 | 备份 |
|---|---|---|---|---|
| A | 待填写 | @待填写 | M1 客户端·采集与任务 | M2 客户端 UI |
| B | 待填写 | @待填写 | M2 客户端·笔记、复习、报告 | M1 采集与上传 |
| C | 待填写 | @hgx555 | M3 后端与数据服务；M6 集成负责人 | M5 服务壳 / 状态机 |
| D | 待填写 | @待填写 | M4 AI 内容 + M5 AI 教练 | M3 后端接口 |

> 默认建议由仓库 owner [@hgx555](https://github.com/hgx555) 暂任集成负责人（C）；如果实际分配不同，直接修改本表即可，不影响其他文件。A/B/D 的 GitHub 用户名需要在首次 PR 前补全。

## 2. 模块边界

以下为计划目录，最终以对应骨架 PR 为准；目录一旦创建，主责人要保持稳定。

| 模块 | 计划目录 | 主要交付 |
|---|---|---|
| M1 客户端·采集与任务 | `android/app/src/main/java/com/team/aistudy/app/`、`feature/capture/`、`core/audio/` | App 骨架、导航/主题、权限、录音/拍照、本地缓存、上传 |
| M2 客户端·笔记与复习 | `feature/notes/`、`feature/review/`、`feature/report/` | 笔记详情与来源跳转、人工纠错、答题/反馈界面、学习报告、导出 |
| M3 后端与数据服务 | `backend/app/`、`backend/tests/`、`docs/api/`、`.github/workflows/` | REST API、数据库、任务状态、mock 数据、接口契约、CI |
| M4 AI 内容理解 | `backend/app/services/ai/content/` | ASR/OCR 适配、长音频分段、结构化笔记、来源对齐、低置信度 |
| M5 AI 学习教练 | `backend/app/services/ai/coach/`、`backend/app/agent/` | Agent 编排、出题、评分、苏格拉底追问、掌握度、复习队列 |
| M6 集成与验证 | `docs/`、`.github/`、Release/tag | 每周联调、APK 打包、用户试用、缺陷清单、隐私检查、演示 |

### 边界约定

- **主责不是独占**：模块主责人对该模块的交付质量负责，但其他人可以补位、review 或提交修复 PR。
- **改别人主责目录前先同步**：先在群里说明目的，再开 PR；PR 中 @ 对应主责人。
- **接口契约改动需要全员知道**：改 `docs/api/openapi.json`、`docs/contracts/samples/` 或数据库字段时，必须同步客户端 DTO、更新样例，并在群里通知。
- **M6 不是第五个人**：M6 是横向责任，由 C 牵头，全员在每个集成节点参与。

## 3. 主责与备份规则

1. 主责人对本模块的接口、测试数据和合并质量负责；
2. 主责人超过 1 个工作日无法继续时，由备份人接手，不能让接口或联调停摆；
3. A 与 B 互备客户端；C 与 D 互备后端/AI；
4. 如果 D 的 AI 任务量过大，C 负责 M5 的服务壳和状态机，D 专注 Prompt、工具调用和评测；
5. 任何成员都可以提出方案，但接口和范围变更要经过团队确认。

## 4. 沟通节奏

| 时间 | 动作 |
|---|---|
| 每天 | 10 分钟站会：昨天完成、今天计划、阻塞、是否要改接口契约 |
| 每周三 / 周五 | 集成检查：合并短分支、跑通闭环、记录缺陷 |
| 每周五 | 打 tag、发布 APK 到 GitHub Release、更新 Project 看板 |
| 第 3 周起 | 功能冻结，只修 bug、隐私、打包和演示相关问题 |

**阻塞处理**：群里发 `[BLOCKED] 模块 + 问题 + 需要谁支持`；不要自己闷着等。

**决策规则**：

- 范围/排期：团队讨论后确定；仓库 owner 在僵持时做最终决定；
- 技术合并与发布：C 把关，但需 1 人 review；
- 模块内部实现：主责人决定，符合接口契约即可；
- 接口契约：全员确认后再合并。

## 5. GitHub 看板约定

- Project 四列：**To Do / In Progress / Review / Done**；
- 每个功能或缺陷先建 Issue，再开 PR；PR 标题写清模块范围；
- 建议标签：`module:M1` … `module:M6`、`type:feature`、`type:bug`、`type:docs`、`priority:P0`、`priority:P1`、`area:android`、`area:backend`、`area:ai`、`area:contract`；
- Milestones：`W1 集成`、`W2 全链路`、`W3 冻结与试用`、`v1.0-beta`。

## 6. 当前待办

- [ ] 填写 A/B/D 的真实姓名和 GitHub 用户名；
- [ ] 确认 C 是否由 [@hgx555](https://github.com/hgx555) 担任集成负责人；
- [ ] 在 GitHub Project 中建立四列看板，并添加基础标签；
- [ ] 第一次 PR 由至少 1 位队友 review 后 Squash merge。

## 7. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-30 | v1.0 | 初始化分工、模块边界、协作与决策规则 |
