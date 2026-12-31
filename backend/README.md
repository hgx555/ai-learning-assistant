# 寻源后端（FastAPI）

当前是最小可运行骨架：

- `GET /api/v1/health`：服务、版本、AI Provider 状态；
- `AI_PROVIDER=mock`：默认 mock；
- `app/services/ai/`：AI Provider 接口与工厂；
- 登录、课程、录音、笔记、题目、作答和报告接口在 API 契约选定后接入。

## 本地启动

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
copy .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

打开 `http://127.0.0.1:8000/docs`。

## 测试

```powershell
cd backend
.venv\Scripts\activate
pytest -q
```

## 结构

```text
backend/
├─ app/
│  ├─ main.py
│  ├─ api/v1/
│  ├─ core/config.py
│  ├─ schemas/
│  └─ services/ai/
├─ tests/
├─ requirements.txt
├─ requirements-dev.txt
└─ .env.example
```

## 下一步

1. API 契约已冻结：`docs/api/openapi.json`（方案 A，说明见 `docs/api/README.md`，样例见 `docs/contracts/samples/`）；
2. 实现注册/登录/JWT 和用户模型（`/auth/*`）；
3. 接入课程、录音上传与 Job 状态机、结构化笔记与来源校验；
4. 接入出题、作答评分（证据校验）、追问、掌握度与学习报告。

> `JWT_SECRET` 在 `.env` 中配置，不能提交真实值；`AI_PROVIDER=real` 的真实模型适配尚未实现。
