#!/usr/bin/env bash
# ============================================================================
# 启动前端静态服务 (端口 8081，后台运行)
# 使用 serve 提供 SPA 支持，自动回退到 index.html
# 用法: ./start_frontend.sh
# ============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
FRONTEND_DIR="$SCRIPT_DIR/frontend"
DIST_DIR="$FRONTEND_DIR/dist"
LOG_FILE="$SCRIPT_DIR/frontend.log"
PORT=8081

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}  TCIA 肺 CT 平台 — 前端启动脚本${NC}"
echo -e "${GREEN}============================================${NC}"

# 1. 检查 dist 目录
if [ ! -d "$DIST_DIR" ]; then
    echo -e "${YELLOW}[警告] dist 目录不存在，正在构建…${NC}"
    cd "$FRONTEND_DIR"
    npm install
    npm run build
    if [ ! -d "$DIST_DIR" ]; then
        echo -e "${RED}[错误] 构建失败，请检查: cd $FRONTEND_DIR && npm run build${NC}"
        exit 1
    fi
fi

cd "$FRONTEND_DIR"

# 2. 检查 serve 是否可用
if ! command -v npx &> /dev/null; then
    echo -e "${RED}[错误] npx 不可用，请安装 Node.js${NC}"
    exit 1
fi

# 3. 检查端口是否被占用
if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    OLD_PID=$(lsof -t -i:$PORT)
    echo -e "${YELLOW}[警告] 端口 $PORT 已被占用 (PID: $OLD_PID)${NC}"
    echo -e "${YELLOW}[操作] 正在终止旧进程…${NC}"
    kill "$OLD_PID" 2>/dev/null
    sleep 1
fi

# 4. 启动前端服务 (serve -s 启用 SPA 模式，所有路由回退到 index.html)
echo -e "${GREEN}[启动] 前端静态服务 → 端口 $PORT${NC}"
nohup npx serve "$DIST_DIR" -l $PORT --single > "$LOG_FILE" 2>&1 &
FRONTEND_PID=$!

sleep 2

# 5. 验证启动
if kill -0 "$FRONTEND_PID" 2>/dev/null; then
    echo -e "${GREEN}============================================${NC}"
    echo -e "${GREEN}  ✅ 前端启动成功！${NC}"
    echo -e "${GREEN}  PID: $FRONTEND_PID${NC}"
    echo -e "${GREEN}  访问地址: http://111.229.151.88:$PORT/${NC}"
    echo -e "${GREEN}  日志文件: $LOG_FILE${NC}"
    echo -e "${GREEN}============================================${NC}"
else
    echo -e "${RED}============================================${NC}"
    echo -e "${RED}  ❌ 前端启动失败！请查看日志:${NC}"
    echo -e "${RED}  tail -f $LOG_FILE${NC}"
    echo -e "${RED}============================================${NC}"
    exit 1
fi
