#!/bin/bash

# NewsDetector 快速验证脚本
# 验证项目配置和依赖是否正确

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 统计变量
TOTAL_CHECKS=0
PASSED_CHECKS=0

# 日志函数
log_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

log_success() {
    echo -e "${GREEN}✅ $1${NC}"
    ((PASSED_CHECKS++))
}

log_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

log_error() {
    echo -e "${RED}❌ $1${NC}"
}

log_header() {
    echo -e "${PURPLE}🔍 $1${NC}"
}

# 检查函数
check_item() {
    local description="$1"
    local check_command="$2"

    echo -n "检查 $description ... "
    ((TOTAL_CHECKS++))

    if eval "$check_command"; then
        log_success "$description"
        return 0
    else
        log_error "$description"
        return 1
    fi
}

# 显示Banner
show_banner() {
    echo -e "${CYAN}
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║    🔍 NewsDetector 项目配置验证工具                           ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
${NC}"
}

# 检查项目文件结构
check_project_structure() {
    log_header "检查项目文件结构"

    check_item "项目根目录存在" "test -d ."
    check_item "后端目录存在" "test -d backend"
    check_item "前端目录存在" "test -d frontend"
    check_item "Docker Compose文件存在" "test -f docker-compose.yml"
    check_item "环境变量模板存在" "test -f .env.example"
    check_item "README文档存在" "test -f README.md"
    check_item "中文README存在" "test -f README_CN.md"
}

# 检查后端配置
check_backend() {
    log_header "检查后端配置"

    check_item "后端主程序存在" "test -f backend/app/main.py"
    check_item "需求文件存在" "test -f backend/requirements.txt"
    check_item "Dockerfile存在" "test -f backend/Dockerfile"
    check_item "数据库模型目录存在" "test -d backend/app/models"
    check_item "API路由目录存在" "test -d backend/app/api"
    check_item "服务目录存在" "test -d backend/app/services"
    check_item "配置文件存在" "test -f backend/app/core/config.py"

    # 统计Python文件
    local py_files=$(find backend -name "*.py" | wc -l)
    log_info "Python文件数量: $py_files"
}

# 检查前端配置
check_frontend() {
    log_header "检查前端配置"

    check_item "前端包配置存在" "test -f frontend/package.json"
    check_item "Next.js配置存在" "test -f frontend/next.config.js"
    check_item "前端Dockerfile存在" "test -f frontend/Dockerfile"
    check_item "TailwindCSS配置存在" "test -f frontend/tailwind.config.js"
    check_item "TypeScript配置存在" "test -f frontend/tsconfig.json"
    check_item "应用目录存在" "test -d frontend/src/app"
    check_item "组件目录存在" "test -d frontend/src/components"
    check_item "状态管理目录存在" "test -d frontend/src/store"
    check_item "类型定义存在" "test -f frontend/src/types/index.ts"

    # 统计TypeScript文件
    local ts_files=$(find frontend -name "*.ts" -o -name "*.tsx" | wc -l)
    log_info "TypeScript文件数量: $ts_files"
}

# 检查Docker配置
check_docker() {
    log_header "检查Docker配置"

    check_item "Docker Compose文件可解析" "docker-compose config > /dev/null 2>&1"
    check_item "后端Dockerfile存在" "test -f backend/Dockerfile"
    check_item "前端Dockerfile存在" "test -f frontend/Dockerfile"

    # 检查Docker Compose服务
    local services=$(docker-compose config --services)
    local expected_services="postgres redis backend frontend worker"

    for service in $expected_services; do
        if echo "$services" | grep -q "$service"; then
            log_success "Docker服务 $service 已配置"
            ((PASSED_CHECKS++))
        else
            log_error "Docker服务 $service 未配置"
        fi
        ((TOTAL_CHECKS++))
    done
}

# 检查启动脚本
check_startup_scripts() {
    log_header "检查启动脚本"

    check_item "Linux启动脚本存在" "test -f start.sh"
    check_item "Linux启动脚本可执行" "test -x start.sh"
    check_item "Windows启动脚本存在" "test -f start.bat"
    check_item "Docker启动脚本存在" "test -f docker-start.sh"
    check_item "Docker启动脚本可执行" "test -x docker-start.sh"
}

# 检查环境变量
check_environment() {
    log_header "检查环境变量"

    if [ -f ".env" ]; then
        check_item "环境变量文件存在" "test -f .env"

        # 检查必要的环境变量
        if grep -q "ZHIPU_API_KEY=" .env && ! grep -q "ZHIPU_API_KEY=$" .env; then
            log_success "Zhipu API密钥已配置"
            ((PASSED_CHECKS++))
        else
            log_warning "Zhipu API密钥未配置"
        fi
        ((TOTAL_CHECKS++))

        if grep -q "SECRET_KEY=" .env && ! grep -q "SECRET_KEY=$" .env && ! grep -q "your-secret-key-here" .env; then
            log_success "安全密钥已配置"
            ((PASSED_CHECKS++))
        else
            log_warning "建议修改默认安全密钥"
        fi
        ((TOTAL_CHECKS++))
    else
        log_warning "环境变量文件不存在，将使用模板"
        ((TOTAL_CHECKS++))
    fi
}

# 检查Git配置
check_git() {
    log_header "检查Git配置"

    check_item "Git仓库已初始化" "test -d .git"
    check_item "README文件已提交" "git log --oneline -- README.md > /dev/null 2>&1"
    check_item "有提交历史" "test $(git rev-list --count HEAD 2>/dev/null) -gt 0"

    # 检查标签
    if git tag --list | grep -q "v1.0.0"; then
        log_success "v1.0.0标签已创建"
        ((PASSED_CHECKS++))
    else
        log_warning "v1.0.0标签未创建"
    fi
    ((TOTAL_CHECKS++))
}

# 检查文档完整性
check_documentation() {
    log_header "检查文档完整性"

    check_item "英文README存在" "test -f README.md"
    check_item "中文README存在" "test -f README_CN.md"
    check_item "启动指南存在" "test -f START_GUIDE.md"
    check_item "项目需求文档存在" "test -f claude.md"
    check_item "GitHub上传指南存在" "test -f GITHUB_UPLOAD_GUIDE.md"
}

# 统计信息
show_statistics() {
    log_header "项目统计信息"

    local total_files=$(find . -type f | wc -l)
    local py_files=$(find . -name "*.py" | wc -l)
    local ts_files=$(find . -name "*.ts" -o -name "*.tsx" | wc -l)
    local config_files=$(find . -name "*.json" -o -name "*.yml" -o -name "*.yaml" -o -name "*.ini" | wc -l)
    local doc_files=$(find . -name "*.md" | wc -l)

    echo -e "${CYAN}📊 项目统计:${NC}"
    echo "   总文件数: $total_files"
    echo "   Python文件: $py_files"
    echo "   TypeScript文件: $ts_files"
    echo "   配置文件: $config_files"
    echo "   文档文件: $doc_files"

    local total_lines=0
    if command -v wc >/dev/null 2>&1; then
        total_lines=$(find . -name "*.py" -o -name "*.ts" -o -name "*.tsx" | xargs wc -l 2>/dev/null | tail -1 | awk '{print $1}' || echo "N/A")
        echo "   代码总行数: $total_lines"
    fi

    local project_size=$(du -sh . 2>/dev/null | cut -f1 || echo "N/A")
    echo "   项目大小: $project_size"
}

# 显示验证结果
show_results() {
    echo ""
    echo -e "${PURPLE}🔍 验证结果${NC}"
    echo "================================"

    if [ $PASSED_CHECKS -eq $TOTAL_CHECKS ]; then
        echo -e "${GREEN}🎉 所有检查通过！项目配置正确。${NC}"
        echo ""
        echo -e "${CYAN}🚀 现在可以启动项目：${NC}"
        echo "   Docker方式: ./docker-start.sh"
        echo "   本地方式:   ./start.sh"
        echo ""
        echo -e "${CYAN}📍 访问地址：${NC}"
        echo "   前端: http://localhost:3000"
        echo "   后端: http://localhost:8000"
        echo "   API文档: http://localhost:8000/docs"
        return 0
    else
        echo -e "${YELLOW}⚠️  部分检查未通过，请参考上述信息修复问题。${NC}"
        echo ""
        echo -e "${CYAN}📋 通过检查: $PASSED_CHECKS/$TOTAL_CHECKS${NC}"
        return 1
    fi
}

# 主程序
main() {
    show_banner

    check_project_structure
    check_backend
    check_frontend
    check_docker
    check_startup_scripts
    check_environment
    check_git
    check_documentation
    show_statistics

    show_results
}

# 运行主程序
main "$@"