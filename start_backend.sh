#!/usr/bin/env bash
# ============================================================================
# 启动 FastAPI 后端 (端口 8001，后台运行)
# 用法: ./start_backend.sh
# ============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/backend"
LOG_FILE="$SCRIPT_DIR/backend.log"
PORT=8001

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}  TCIA 肺 CT 平台 — 后端启动脚本${NC}"
echo -e "${GREEN}============================================${NC}"

# 1. 检查后端目录
if [ ! -d "$BACKEND_DIR" ]; then
    echo -e "${RED}[错误] 后端目录不存在: $BACKEND_DIR${NC}"
    exit 1
fi

cd "$BACKEND_DIR"

# 2. 检查虚拟环境
if [ -f ".venv/bin/activate" ]; then
    echo -e "${GREEN}[信息] 激活虚拟环境 .venv${NC}"
    source .venv/bin/activate
elif [ -f "venv/bin/activate" ]; then
    echo -e "${GREEN}[信息] 激活虚拟环境 venv${NC}"
    source venv/bin/activate
else
    echo -e "${YELLOW}[警告] 未找到虚拟环境，使用系统 Python${NC}"
fi

# 3. 检查依赖
python -c "import fastapi, uvicorn" 2>/dev/null || {
    echo -e "${RED}[错误] 缺少 fastapi/uvicorn，请先运行: pip install -r requirements.txt${NC}"
    exit 1
}

# 4. 检查端口是否被占用
if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    OLD_PID=$(lsof -t -i:$PORT)
    echo -e "${YELLOW}[警告] 端口 $PORT 已被占用 (PID: $OLD_PID)${NC}"
    echo -e "${YELLOW}[操作] 正在终止旧进程…${NC}"
    kill "$OLD_PID" 2>/dev/null
    sleep 1
fi

# 5. 启动后端
echo -e "${GREEN}[启动] FastAPI 后端 → 端口 $PORT${NC}"
nohup uvicorn app.main:app --host 0.0.0.0 --port $PORT > "$LOG_FILE" 2>&1 &
BACKEND_PID=$!

sleep 2

# 6. 验证启动
if kill -0 "$BACKEND_PID" 2>/dev/null; then
    echo -e "${GREEN}============================================${NC}"
    echo -e "${GREEN}  ✅ 后端启动成功！${NC}"
    echo -e "${GREEN}  PID: $BACKEND_PID${NC}"
    echo -e "${GREEN}  API 地址: http://111.229.151.88:$PORT/api${NC}"
    echo -e "${GREEN}  Swagger:  http://111.229.151.88:$PORT/docs${NC}"
    echo -e "${GREEN}  日志文件: $LOG_FILE${NC}"
    echo -e "${GREEN}============================================${NC}"
else
    echo -e "${RED}============================================${NC}"
    echo -e "${RED}  ❌ 后端启动失败！请查看日志:${NC}"
    echo -e "${RED}  tail -f $LOG_FILE${NC}"
    echo -e "${RED}============================================${NC}"
    exit 1
fi
