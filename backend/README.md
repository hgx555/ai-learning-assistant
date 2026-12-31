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

1. 等团队在 `docs/api/contract-options.md` 中选定 API 方案；
2. 实现注册/登录/JWT 和用户模型；
3. 冻结 `docs/api/openapi.json` 并补样例 JSON；
4. 接入课程、上传任务、笔记、出题、作答与掌握度。

> `JWT_SECRET` 在 `.env` 中配置，不能提交真实值；`AI_PROVIDER=real` 的真实模型适配尚未实现。
