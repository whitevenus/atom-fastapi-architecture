# FastAPI Atom Architecture

**从零自建的一套前后端架构**，参照 [fastapi-best-architecture](https://github.com/fastapi-practices/fastapi_best_architecture)（FBA）与 [fastapi_best_architecture_ui](https://github.com/fastapi-practices/fba_ui)（FBA_UI）的设计思路，保留伪三层与前端分层，代码完全属于本仓库、可自由扩展。

## 仓库结构

```
fastapi-atom-architecture/
├── backend/          # 自建后端（FastAPI + 伪三层）
├── frontend/         # 自建前端（Vue 3 + Vite + Ant Design Vue）
├── fastapi-best-architecture/      # 参考：FBA 后端
├── fastapi_best_architecture_ui/  # 参考：FBA_UI 前端
├── 搭建指南.md        # 如何运行「参考项目」的说明
└── 从零搭建说明.md    # 本自建架构的对照与扩展说明
```

## 快速运行（自建后端 + 自建前端）

### 1. 后端（需配置 PostgreSQL）

在**项目根目录** `fastapi-atom-architecture` 下执行（这样 `backend` 才能作为包被找到）：

```bash
cd fastapi-atom-architecture
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
# 首次会从 backend/.env.example 复制生成 backend/.env，请先配置 PostgreSQL 连接后运行
uvicorn backend.main:app --reload
```

后端地址：<http://127.0.0.1:8000>  
文档：<http://127.0.0.1:8000/docs>

### 2. 前端

```bash
cd frontend
pnpm install
pnpm dev
```

前端地址：<http://localhost:5173>  
- 登录页：任意用户名/密码可进入（演示用）  
- 首页：会请求后端 `/health`  
- 示例：会请求后端 `/api/v1/demo/items`

## 架构对照（自建 vs 参考）

| 层级/概念 | FBA（参考） | 本仓库（自建） |
|----------|-------------|----------------|
| 视图层 | `backend/app/admin/api` | `backend/app/demo/api.py` |
| 数据传输 | `backend/app/admin/schema` | `backend/app/demo/schema.py` |
| 业务逻辑 | `backend/app/admin/service` | `backend/app/demo/service.py` |
| 数据访问 | `backend/app/admin/crud` | `backend/app/demo/crud.py` |
| 模型 | `backend/app/admin/model` | `backend/app/demo/model.py` |
| 配置 | `backend/core/conf.py` | `backend/core/conf.py` |
| 前端请求 | FBA_UI `apps/web-antd/src/api` | `frontend/src/api` |
| 前端布局/路由 | FBA_UI layouts + router | `frontend/src/layouts` + `frontend/src/router` |

详细说明与扩展方式见 **[从零搭建说明.md](./从零搭建说明.md)**。

## 参考项目

- [FastAPI Best Architecture](https://github.com/fastapi-practices/fastapi_best_architecture)（后端）
- [FBA UI](https://github.com/fastapi-practices/fba_ui)（前端）

## License

MIT
