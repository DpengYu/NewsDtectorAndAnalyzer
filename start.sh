#!/bin/bash

# NewsDetector 一键启动脚本
# 自动启动前端和后端服务

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 项目信息
PROJECT_NAME="NewsDetector"
BACKEND_DIR="backend"
FRONTEND_DIR="frontend"
BACKEND_PORT=8000
FRONTEND_PORT=3000

# 日志函数
log_info() {
    echo -e "${BLUE}ℹ️  INFO: $1${NC}"
}

log_success() {
    echo -e "${GREEN}✅ SUCCESS: $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠️  WARNING: $1${NC}"
}

log_error() {
    echo -e "${RED}❌ ERROR: $1${NC}"
}

log_header() {
    echo -e "${PURPLE}🚀 $1${NC}"
}

# 显示Banner
show_banner() {
    echo -e "${CYAN}
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║    🎯 NewsDetector - AI爆款内容检测平台                         ║
║                                                              ║
║    🌐 多平台监控 | 🤖 AI分析 | 📊 实时仪表盘 | 📧 智能通知      ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
${NC}"
}

# 检查依赖
check_dependencies() {
    log_header "检查系统依赖"

    # 检查Docker
    if ! command -v docker &> /dev/null; then
        log_error "Docker未安装，请先安装Docker"
        exit 1
    fi

    # 检查Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose未安装，请先安装Docker Compose"
        exit 1
    fi

    log_success "系统依赖检查通过"
}

# 检查环境变量文件
check_env_file() {
    if [ ! -f ".env" ]; then
        log_warning ".env文件不存在，正在创建..."
        cp .env.example .env
        log_info "请编辑 .env 文件配置你的API密钥和设置"
        echo -e "${YELLOW}📝 编辑建议：${NC}"
        echo "   - ZHIPU_API_KEY: 你的智谱AI API密钥"
        echo "   - SMTP_*: 邮件服务配置"
        echo "   - SECRET_KEY: 安全密钥（建议更改）"
        echo ""
        read -p "按Enter键继续..." -r
    else
        log_success "环境变量文件已存在"
    fi
}

# 启动数据库服务
start_database() {
    log_header "启动数据库服务"

    # 启动PostgreSQL和Redis
    docker-compose up -d postgres redis

    # 等待数据库启动
    log_info "等待数据库启动..."
    sleep 10

    # 检查数据库连接
    if docker-compose exec -T postgres pg_isready -U newsdetector_user -d newsdetector > /dev/null 2>&1; then
        log_success "PostgreSQL启动成功"
    else
        log_error "PostgreSQL启动失败"
        exit 1
    fi

    # 检查Redis连接
    if docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; then
        log_success "Redis启动成功"
    else
        log_error "Redis启动失败"
        exit 1
    fi
}

# 数据库迁移
run_migrations() {
    log_header "运行数据库迁移"

    # 激活Python虚拟环境
    if [ ! -d "$BACKEND_DIR/venv" ]; then
        log_info "创建Python虚拟环境..."
        cd "$BACKEND_DIR"
        python3 -m venv venv
        source venv/bin/activate
        pip install -r requirements.txt
        cd ..
    else
        log_info "激活Python虚拟环境..."
        cd "$BACKEND_DIR"
        source venv/bin/activate
    fi

    # 运行数据库迁移
    log_info "执行数据库迁移..."
    alembic upgrade head

    cd ..
    log_success "数据库迁移完成"
}

# 启动后端服务
start_backend() {
    log_header "启动后端服务"

    # 激活虚拟环境
    cd "$BACKEND_DIR"
    source venv/bin/activate

    # 检查后端依赖
    if [ ! -d "venv" ] || [ ! -f "venv/pyvenv.cfg" ]; then
        log_info "安装后端依赖..."
        pip install -r requirements.txt
    fi

    # 启动后端服务（后台运行）
    log_info "启动FastAPI后端服务..."
    nohup uvicorn app.main:app --host 0.0.0.0 --port $BACKEND_PORT --reload > ../logs/backend.log 2>&1 &
    BACKEND_PID=$!
    echo $BACKEND_PID > ../logs/backend.pid

    cd ..
    log_success "后端服务已启动 (PID: $BACKEND_PID, 端口: $BACKEND_PORT)"
}

# 启动前端服务
start_frontend() {
    log_header "启动前端服务"

    cd "$FRONTEND_DIR"

    # 检查Node.js依赖
    if [ ! -d "node_modules" ]; then
        log_info "安装前端依赖..."
        npm install
    fi

    # 启动前端服务（后台运行）
    log_info "启动Next.js前端服务..."
    nohup npm run dev > ../logs/frontend.log 2>&1 &
    FRONTEND_PID=$!
    echo $FRONTEND_PID > ../logs/frontend.pid

    cd ..
    log_success "前端服务已启动 (PID: $FRONTEND_PID, 端口: $FRONTEND_PORT)"
}

# 创建日志目录
create_log_dir() {
    mkdir -p logs
    > logs/backend.log
    > logs/frontend.log
    > logs/startup.log
}

# 健康检查
health_check() {
    log_header "执行健康检查"

    # 等待服务启动
    log_info "等待服务启动..."
    sleep 15

    # 检查后端健康状态
    if curl -f http://localhost:$BACKEND_PORT/health > /dev/null 2>&1; then
        log_success "后端服务健康检查通过"
    else
        log_warning "后端服务健康检查失败，请查看日志"
    fi

    # 检查前端服务
    if curl -f http://localhost:$FRONTEND_PORT > /dev/null 2>&1; then
        log_success "前端服务健康检查通过"
    else
        log_warning "前端服务健康检查失败，请查看日志"
    fi
}

# 显示服务状态
show_status() {
    log_header "服务状态"

    echo -e "${CYAN}🌐 前端服务: http://localhost:$FRONTEND_PORT${NC}"
    echo -e "${CYAN}🔧 后端API: http://localhost:$BACKEND_PORT${NC}"
    echo -e "${CYAN}📚 API文档: http://localhost:$BACKEND_PORT/docs${NC}"
    echo -e "${CYAN}🗄️  数据库: PostgreSQL (端口: 5432)${NC}"
    echo -e "${CYAN}💾 缓存: Redis (端口: 6379)${NC}"
    echo ""

    echo -e "${YELLOW}📋 日志文件:${NC}"
    echo "   后端日志: logs/backend.log"
    echo "   前端日志: logs/frontend.log"
    echo ""

    echo -e "${GREEN}🎉 NewsDetector启动完成！${NC}"
}

# 停止服务函数
stop_services() {
    log_header "停止所有服务"

    # 停止前端服务
    if [ -f "logs/frontend.pid" ]; then
        FRONTEND_PID=$(cat logs/frontend.pid)
        if kill -0 $FRONTEND_PID 2>/dev/null; then
            kill $FRONTEND_PID
            log_success "前端服务已停止"
        fi
        rm -f logs/frontend.pid
    fi

    # 停止后端服务
    if [ -f "logs/backend.pid" ]; then
        BACKEND_PID=$(cat logs/backend.pid)
        if kill -0 $BACKEND_PID 2>/dev/null; then
            kill $BACKEND_PID
            log_success "后端服务已停止"
        fi
        rm -f logs/backend.pid
    fi

    # 停止数据库服务
    docker-compose down postgres redis

    log_success "所有服务已停止"
}

# 重启服务
restart_services() {
    log_header "重启服务"
    stop_services
    sleep 5
    start_all_services
}

# 启动所有服务
start_all_services() {
    show_banner
    create_log_dir

    # 检查依赖
    check_dependencies

    # 检查环境配置
    check_env_file

    # 启动数据库
    start_database

    # 数据库迁移
    run_migrations

    # 启动后端服务
    start_backend

    # 启动前端服务
    start_frontend

    # 健康检查
    health_check

    # 显示状态
    show_status
}

# 显示帮助信息
show_help() {
    echo "NewsDetector 启动脚本"
    echo ""
    echo "用法: $0 [命令]"
    echo ""
    echo "命令:"
    echo "  start     启动所有服务 (默认)"
    echo "  stop      停止所有服务"
    echo "  restart   重启所有服务"
    echo "  status    显示服务状态"
    echo "  logs      显示日志"
    echo "  help      显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  $0 start    # 启动服务"
    echo "  $0 stop     # 停止服务"
    echo "  $0 logs     # 查看日志"
}

# 显示日志
show_logs() {
    echo "选择要查看的日志："
    echo "1) 后端日志"
    echo "2) 前端日志"
    echo "3) 数据库日志"
    echo "4) 所有日志"
    echo ""
    read -p "请输入选择 (1-4): " -n 1 -r
    echo ""

    case $REPLY in
        1)
            tail -f logs/backend.log
            ;;
        2)
            tail -f logs/frontend.log
            ;;
        3)
            docker-compose logs -f postgres redis
            ;;
        4)
            docker-compose logs -f
            ;;
        *)
            log_error "无效选择"
            ;;
    esac
}

# 主程序
main() {
    # 解析命令行参数
    case "${1:-start}" in
        start)
            start_all_services
            ;;
        stop)
            stop_services
            ;;
        restart)
            restart_services
            ;;
        status)
            show_status
            ;;
        logs)
            show_logs
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            log_error "未知命令: $1"
            show_help
            exit 1
            ;;
    esac
}

# 信号处理
trap 'log_warning "接收到中断信号，正在清理..."; stop_services; exit 1' INT TERM

# 运行主程序
main "$@"