# 🚀 TCIA 肺 CT 平台 — 服务器部署文档

## 一、服务器信息

| 项目 | 地址 |
|------|------|
| 服务器 IP | `111.229.151.88` |
| 前端访问 | `http://111.229.151.88:8081/` |
| 后端接口 | `http://111.229.151.88:8001/api` |
| 后端文档 (Swagger) | `http://111.229.151.88:8001/docs` |
| 健康检查 | `http://111.229.151.88:8001/api/health` |

**老师最终只需打开：`http://111.229.151.88:8081/`**

---

## 二、部署前准备（服务器上执行一次）

### 1. 将项目上传到服务器

```bash
# 在本地执行，将整个项目目录上传到服务器
scp -r "D:\project python web" user@111.229.151.88:/home/user/tcia-platform/
```

或者使用 Git：
```bash
# 在服务器上
cd /home/user
git clone <你的仓库地址> tcia-platform
```

### 2. 安装 Python 依赖

```bash
cd /home/user/tcia-platform/backend

# 建议先创建虚拟环境
python3 -m venv .venv
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 安装 Node.js 依赖并构建前端

```bash
cd /home/user/tcia-platform/frontend

# 安装依赖
npm install

# 构建生产版本（会读取 .env.production）
npm run build
```

构建完成后 `dist/` 目录即为前端静态文件。

---

## 三、启动服务

### 方式 A：使用启动脚本（推荐）

```bash
# 确保脚本有执行权限
chmod +x start_backend.sh
chmod +x start_frontend.sh

# 启动后端（后台运行，端口 8001）
./start_backend.sh

# 启动前端（后台运行，端口 8081）
./start_frontend.sh
```

### 方式 B：手动启动

```bash
# 终端 1：启动后端
cd /home/user/tcia-platform/backend
source .venv/bin/activate
nohup uvicorn app.main:app --host 0.0.0.0 --port 8001 > ../backend.log 2>&1 &

# 终端 2：启动前端
cd /home/user/tcia-platform/frontend
nohup npx serve dist -l 8081 --single > ../frontend.log 2>&1 &
```

---

## 四、验证部署

```bash
# 1. 检查后端是否启动
curl http://111.229.151.88:8001/
# 返回: {"status":"ok","message":"Lung CT backend is running",...}

# 2. 检查 Swagger 文档
curl http://111.229.151.88:8001/docs
# 返回: HTML 页面

# 3. 检查前端
curl http://111.229.151.88:8081/
# 返回: 前端 HTML 页面

# 4. 检查进程是否活
ps aux | grep uvicorn
ps aux | grep "serve"
```

---

## 五、停止服务

```bash
# 查找并终止后端
pkill -f "uvicorn app.main:app"

# 查找并终止前端
pkill -f "serve dist"

# 或者通过端口终止
kill $(lsof -t -i:8001)
kill $(lsof -t -i:8081)
```

---

## 六、查看日志

```bash
# 后端日志
tail -f backend.log

# 前端日志
tail -f frontend.log
```

---

## 七、常见问题排查

### 1. 前端页面空白或接口报错

检查 `.env.production` 中的 `VITE_API_BASE_URL` 是否正确：
```
VITE_API_BASE_URL=http://111.229.151.88:8001
```
修改后需要**重新构建**：`npm run build`

### 2. CORS 跨域错误

确认 `backend/app/main.py` 中 CORS 配置包含了前端地址：
```python
allow_origins=[
    "http://111.229.151.88:8081",  # 生产服务器
    "http://localhost:5173",       # 本地开发（Vite）
    "http://127.0.0.1:8081",       # 本地预览
]
```

### 3. 端口被占用

```bash
# 查看端口占用
lsof -i :8001
lsof -i :8081

# 强制释放端口
kill -9 $(lsof -t -i:8001)
kill -9 $(lsof -t -i:8081)
```

### 4. 后端启动失败 — 缺少模块

```bash
cd backend
pip install -r requirements.txt
```

### 5. 前端构建失败

```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run build
```

### 6. 图表不显示 / 数据为空

确认后端数据流水线已运行：
```bash
curl -X POST http://111.229.151.88:8001/api/coursework/run
```

---

## 八、环境变量说明

| 变量 | 文件 | 说明 |
|------|------|------|
| `VITE_API_BASE_URL` | `frontend/.env.production` | 后端 API 地址 |
| `VITE_API_BASE_URL` | `frontend/.env.development` | 本地开发后端地址 |

生产环境（`.env.production`）：
```
VITE_API_BASE_URL=http://111.229.151.88:8001
```

开发环境（`.env.development`，默认）：
```
VITE_API_BASE_URL=http://127.0.0.1:8000
```

---

## 九、目录结构（部署相关）

```
tcia-platform/
├── backend/
│   ├── app/
│   │   └── main.py          # FastAPI 主入口（含 CORS）
│   ├── coursework/           # 数据流水线模块
│   ├── data/                 # CT / Mask / 结果数据
│   ├── requirements.txt      # Python 依赖
│   └── start_backend.sh      # 启动脚本（项目根目录）
├── frontend/
│   ├── src/
│   │   ├── store/index.js    # 全局状态 + API_BASE
│   │   ├── views/            # 页面组件
│   │   └── components/       # 通用组件
│   ├── .env.production       # 生产环境变量
│   ├── .env.development      # 开发环境变量
│   ├── package.json
│   ├── dist/                 # 构建产物
│   └── start_frontend.sh     # 启动脚本（项目根目录）
├── DEPLOY.md                 # 本文档
├── start_backend.sh
└── start_frontend.sh
```

---

## 十、快速命令备忘

```bash
# === 首次部署 ===
cd ~/tcia-platform/backend && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
cd ~/tcia-platform/frontend && npm install && npm run build

# === 启动所有服务 ===
./start_backend.sh && ./start_frontend.sh

# === 停止所有服务 ===
pkill -f "uvicorn app.main:app"
pkill -f "serve dist"

# === 更新部署（代码修改后）===
cd ~/tcia-platform && git pull
cd frontend && npm run build
pkill -f "uvicorn app.main:app"
cd ../backend && source .venv/bin/activate && nohup uvicorn app.main:app --host 0.0.0.0 --port 8001 > ../backend.log 2>&1 &
```
