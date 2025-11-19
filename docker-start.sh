#!/bin/bash

# NewsDetector Docker一键启动脚本
# 使用Docker Compose启动所有服务

set -e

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
║    🎯 NewsDetector - AI爆款内容检测平台 (Docker版)            ║
║                                                              ║
║    🌐 多平台监控 | 🤖 AI分析 | 📊 实时仪表盘 | 📧 智能通知      ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
${NC}"
}

# 检查Docker依赖
check_docker() {
    log_header "检查Docker环境"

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

    # 检查Docker服务状态
    if ! docker info &> /dev/null; then
        log_error "Docker服务未启动，请启动Docker服务"
        exit 1
    fi

    log_success "Docker环境检查通过"
}

# 检查环境变量文件
check_env_file() {
    if [ ! -f ".env" ]; then
        log_warning ".env文件不存在，正在创建..."
        cp .env.example .env
        log_info "请编辑 .env 文件配置你的API密钥和设置"
        echo -e "${YELLOW}📝 必要配置：${NC}"
        echo "   - ZHIPU_API_KEY: 你的智谱AI API密钥"
        echo "   - SECRET_KEY: 安全密钥（建议更改）"
        echo "   - 可选配置SMTP_*用于邮件通知"
        echo ""
        read -p "按Enter键继续..." -r
    else
        log_success "环境变量文件已存在"
    fi
}

# 构建镜像
build_images() {
    log_header "构建Docker镜像"

    log_info "构建后端镜像..."
    docker-compose build backend

    log_info "构建前端镜像..."
    docker-compose build frontend

    log_success "所有镜像构建完成"
}

# 启动服务
start_services() {
    log_header "启动所有服务"

    # 启动数据库和缓存
    log_info "启动数据库和缓存服务..."
    docker-compose up -d postgres redis

    # 等待数据库启动
    log_info "等待数据库启动..."
    sleep 15

    # 启动应用服务
    log_info "启动应用服务..."
    docker-compose up -d backend frontend worker

    log_success "所有服务启动完成"
}

# 健康检查
health_check() {
    log_header "执行健康检查"

    # 等待服务启动
    log_info "等待服务完全启动..."
    sleep 30

    # 检查后端健康状态
    for i in {1..10}; do
        if curl -f http://localhost:$BACKEND_PORT/health > /dev/null 2>&1; then
            log_success "后端服务健康检查通过"
            break
        elif [ $i -eq 10 ]; then
            log_warning "后端服务健康检查失败，请检查日志"
        else
            log_info "等待后端服务启动... ($i/10)"
            sleep 10
        fi
    done

    # 检查前端服务
    for i in {1..10}; do
        if curl -f http://localhost:$FRONTEND_PORT > /dev/null 2>&1; then
            log_success "前端服务健康检查通过"
            break
        elif [ $i -eq 10 ]; then
            log_warning "前端服务健康检查失败，请检查日志"
        else
            log_info "等待前端服务启动... ($i/10)"
            sleep 10
        fi
    done

    # 检查数据库连接
    if docker-compose exec -T postgres pg_isready -U newsdetector_user -d newsdetector > /dev/null 2>&1; then
        log_success "数据库连接正常"
    else
        log_warning "数据库连接异常"
    fi

    # 检查Redis连接
    if docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; then
        log_success "Redis连接正常"
    else
        log_warning "Redis连接异常"
    fi
}

# 显示服务状态
show_status() {
    log_header "服务状态"

    echo -e "${CYAN}🌐 前端服务: http://localhost:$FRONTEND_PORT${NC}"
    echo -e "${CYAN}🔧 后端API: http://localhost:$BACKEND_PORT${NC}"
    echo -e "${CYAN}📚 API文档: http://localhost:$BACKEND_PORT/docs${NC}"
    echo ""

    # 显示容器状态
    echo -e "${YELLOW}📦 容器状态:${NC}"
    docker-compose ps
    echo ""

    # 显示资源使用情况
    echo -e "${YELLOW}💾 资源使用:${NC}"
    docker-compose exec -T postgres sh -c "PGPASSWORD=newsdetector_password psql -U newsdetector_user -d newsdetector -c 'SELECT COUNT(*) as total_contents FROM content_items;' 2>/dev/null || echo '数据库尚未初始化'"
    echo ""

    echo -e "${GREEN}🎉 NewsDetector Docker启动完成！${NC}"
    echo ""
    echo -e "${CYAN}📋 常用命令:${NC}"
    echo "  查看日志: docker-compose logs -f [service_name]"
    echo "  停止服务: docker-compose down"
    echo "  重启服务: docker-compose restart"
    echo "  进入容器: docker-compose exec [service_name] sh"
}

# 停止服务
stop_services() {
    log_header "停止所有服务"

    docker-compose down
    log_success "所有服务已停止"
}

# 重启服务
restart_services() {
    log_header "重启服务"
    stop_services
    sleep 5
    start_all_services
}

# 查看日志
show_logs() {
    echo "选择要查看的日志："
    echo "1) 所有服务日志"
    echo "2) 后端服务日志"
    echo "3) 前端服务日志"
    echo "4) 数据库日志"
    echo "5) 后台任务日志"
    echo ""
    read -p "请输入选择 (1-5): " -n 1 -r
    echo ""

    case $REPLY in
        1)
            docker-compose logs -f
            ;;
        2)
            docker-compose logs -f backend
            ;;
        3)
            docker-compose logs -f frontend
            ;;
        4)
            docker-compose logs -f postgres
            ;;
        5)
            docker-compose logs -f worker
            ;;
        *)
            log_error "无效选择"
            ;;
    esac
}

# 清理资源
cleanup() {
    log_header "清理Docker资源"

    read -p "确认删除所有容器、镜像和数据？(y/N): " -n 1 -r
    echo ""

    if [[ $REPLY =~ ^[Yy]$ ]]; then
        docker-compose down -v --rmi all
        docker system prune -f
        log_success "清理完成"
    else
        log_info "取消清理"
    fi
}

# 更新服务
update_services() {
    log_header "更新服务"

    log_info "拉取最新代码..."
    git pull origin main

    log_info "重新构建镜像..."
    docker-compose build --no-cache

    log_info "重启服务..."
    docker-compose down
    docker-compose up -d

    log_success "更新完成"
}

# 显示帮助
show_help() {
    echo "NewsDetector Docker启动脚本"
    echo ""
    echo "用法: $0 [命令]"
    echo ""
    echo "命令:"
    echo "  start     启动所有服务 (默认)"
    echo "  stop      停止所有服务"
    echo "  restart   重启所有服务"
    echo "  logs      查看服务日志"
    echo "  status    显示服务状态"
    echo "  build     重新构建镜像"
    echo "  cleanup   清理Docker资源"
    echo "  update    更新服务"
    echo "  help      显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  $0 start     # 启动服务"
    echo "  $0 logs      # 查看日志"
    echo "  $0 cleanup   # 清理资源"
}

# 主程序
main() {
    case "${1:-start}" in
        start)
            show_banner
            check_docker
            check_env_file
            build_images
            start_services
            health_check
            show_status
            ;;
        stop)
            stop_services
            ;;
        restart)
            restart_services
            ;;
        logs)
            show_logs
            ;;
        status)
            show_status
            ;;
        build)
            check_docker
            build_images
            ;;
        cleanup)
            cleanup
            ;;
        update)
            update_services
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