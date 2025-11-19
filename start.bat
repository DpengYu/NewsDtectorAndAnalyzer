@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

:: NewsDetector 一键启动脚本 (Windows版本)
:: 自动启动前端和后端服务

title NewsDetector 一键启动脚本

:: 颜色定义
set "RED=[91m"
set "GREEN=[92m"
set "YELLOW=[93m"
set "BLUE=[94m"
set "PURPLE=[95m"
set "CYAN=[96m"
set "NC=[0m"

:: 项目信息
set "PROJECT_NAME=NewsDetector"
set "BACKEND_DIR=backend"
set "FRONTEND_DIR=frontend"
set "BACKEND_PORT=8000"
set "FRONTEND_PORT=3000"

:: 日志函数
:log_info
echo %BLUE%ℹ️  INFO: %~1%NC%
goto :eof

:log_success
echo %GREEN%✅ SUCCESS: %~1%NC%
goto :eof

:log_warning
echo %YELLOW%⚠️  WARNING: %~1%NC%
goto :eof

:log_error
echo %RED%❌ ERROR: %~1%NC%
goto :eof

:log_header
echo %PURPLE%🚀 %~1%NC%
goto :eof

:: 显示Banner
:show_banner
echo %CYAN%
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║    🎯 NewsDetector - AI爆款内容检测平台                         ║
echo ║                                                              ║
echo ║    🌐 多平台监控 | 🤖 AI分析 | 📊 实时仪表盘 | 📧 智能通知      ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo %NC%
goto :eof

:: 检查依赖
:check_dependencies
call :log_header "检查系统依赖"

:: 检查Docker
docker --version >nul 2>&1
if !errorlevel! neq 0 (
    call :log_error "Docker未安装，请先安装Docker Desktop"
    pause
    exit /b 1
)

:: 检查Docker Compose
docker-compose --version >nul 2>&1
if !errorlevel! neq 0 (
    call :log_error "Docker Compose未安装，请先安装Docker Compose"
    pause
    exit /b 1
)

call :log_success "系统依赖检查通过"
goto :eof

:: 检查环境变量文件
:check_env_file
if not exist ".env" (
    call :log_warning ".env文件不存在，正在创建..."
    copy ".env.example" ".env" >nul
    call :log_info "请编辑 .env 文件配置你的API密钥和设置"
    echo %YELLOW%📝 编辑建议：%NC%
    echo    - ZHIPU_API_KEY: 你的智谱AI API密钥
    echo    - SMTP_*: 邮件服务配置
    echo    - SECRET_KEY: 安全密钥（建议更改）
    echo.
    pause
) else (
    call :log_success "环境变量文件已存在"
)
goto :eof

:: 启动数据库服务
:start_database
call :log_header "启动数据库服务"

:: 启动PostgreSQL和Redis
docker-compose up -d postgres redis

:: 等待数据库启动
call :log_info "等待数据库启动..."
timeout /t 15 /nobreak >nul

:: 检查数据库连接
docker-compose exec -T postgres pg_isready -U newsdetector_user -d newsdetector >nul 2>&1
if !errorlevel! equ 0 (
    call :log_success "PostgreSQL启动成功"
) else (
    call :log_error "PostgreSQL启动失败"
    pause
    exit /b 1
)

:: 检查Redis连接
docker-compose exec -T redis redis-cli ping >nul 2>&1
if !errorlevel! equ 0 (
    call :log_success "Redis启动成功"
) else (
    call :log_error "Redis启动失败"
    pause
    exit /b 1
)
goto :eof

:: 数据库迁移
:run_migrations
call :log_header "运行数据库迁移"

:: 激活Python虚拟环境
cd "%BACKEND_DIR%"

if not exist "venv" (
    call :log_info "创建Python虚拟环境..."
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    call :log_info "激活Python虚拟环境..."
    call venv\Scripts\activate.bat
)

:: 运行数据库迁移
call :log_info "执行数据库迁移..."
alembic upgrade head

cd ..
call :log_success "数据库迁移完成"
goto :eof

:: 启动后端服务
:start_backend
call :log_header "启动后端服务"

cd "%BACKEND_DIR%"
call venv\Scripts\activate.bat

:: 检查后端依赖
if not exist "venv\pyvenv.cfg" (
    call :log_info "安装后端依赖..."
    pip install -r requirements.txt
)

:: 启动后端服务（后台运行）
call :log_info "启动FastAPI后端服务..."
start /B cmd /c "uvicorn app.main:app --host 0.0.0.0 --port %BACKEND_PORT% --reload > ..\logs\backend.log 2>&1"

cd ..
call :log_success "后端服务已启动 (端口: %BACKEND_PORT%)"
goto :eof

:: 启动前端服务
:start_frontend
call :log_header "启动前端服务"

cd "%FRONTEND_DIR%"

:: 检查Node.js依赖
if not exist "node_modules" (
    call :log_info "安装前端依赖..."
    npm install
)

:: 启动前端服务（后台运行）
call :log_info "启动Next.js前端服务..."
start /B cmd /c "npm run dev > ..\logs\frontend.log 2>&1"

cd ..
call :log_success "前端服务已启动 (端口: %FRONTEND_PORT%)"
goto :eof

:: 创建日志目录
:create_log_dir
if not exist "logs" mkdir logs
echo. > logs\backend.log
echo. > logs\frontend.log
echo. > logs\startup.log
goto :eof

:: 健康检查
:health_check
call :log_header "执行健康检查"

:: 等待服务启动
call :log_info "等待服务启动..."
timeout /t 20 /nobreak >nul

:: 检查后端健康状态
curl -f http://localhost:%BACKEND_PORT%/health >nul 2>&1
if !errorlevel! equ 0 (
    call :log_success "后端服务健康检查通过"
) else (
    call :log_warning "后端服务健康检查失败，请查看日志"
)

:: 检查前端服务
curl -f http://localhost:%FRONTEND_PORT% >nul 2>&1
if !errorlevel! equ 0 (
    call :log_success "前端服务健康检查通过"
) else (
    call :log_warning "前端服务健康检查失败，请查看日志"
)
goto :eof

:: 显示服务状态
:show_status
call :log_header "服务状态"

echo %CYAN%🌐 前端服务: http://localhost:%FRONTEND_PORT%%NC%
echo %CYAN%🔧 后端API: http://localhost:%BACKEND_PORT%%NC%
echo %CYAN%📚 API文档: http://localhost:%BACKEND_PORT%/docs%NC%
echo %CYAN%🗄️  数据库: PostgreSQL (端口: 5432)%NC%
echo %CYAN%💾 缓存: Redis (端口: 6379)%NC%
echo.

echo %YELLOW%📋 日志文件:%NC%
echo    后端日志: logs\backend.log
echo    前端日志: logs\frontend.log
echo.

echo %GREEN%🎉 NewsDetector启动完成！%NC%
echo.
echo %YELLOW%按任意键打开浏览器访问前端...%NC%
pause >nul
start http://localhost:%FRONTEND_PORT%
goto :eof

:: 停止服务
:stop_services
call :log_header "停止所有服务"

:: 停止Node.js进程
taskkill /f /im node.exe >nul 2>&1
call :log_success "前端服务已停止"

:: 停止Python进程
taskkill /f /im python.exe >nul 2>&1
call :log_success "后端服务已停止"

:: 停止数据库服务
docker-compose down postgres redis
call :log_success "数据库服务已停止"

call :log_success "所有服务已停止"
goto :eof

:: 启动所有服务
:start_all_services
call :show_banner
call :create_log_dir

:: 检查依赖
call :check_dependencies

:: 检查环境配置
call :check_env_file

:: 启动数据库
call :start_database

:: 数据库迁移
call :run_migrations

:: 启动后端服务
call :start_backend

:: 启动前端服务
call :start_frontend

:: 健康检查
call :health_check

:: 显示状态
call :show_status
goto :eof

:: 显示帮助
:show_help
echo NewsDetector 启动脚本 (Windows版本)
echo.
echo 用法: %~n0 [命令]
echo.
echo 命令:
echo   start     启动所有服务 (默认)
echo   stop      停止所有服务
echo   status    显示服务状态
echo   logs      显示日志
echo   help      显示此帮助信息
echo.
echo 示例:
echo   %~n0 start    # 启动服务
echo   %~n0 stop     # 停止服务
echo   %~n0 logs     # 查看日志
goto :eof

:: 显示日志
:show_logs
echo 选择要查看的日志：
echo 1) 后端日志
echo 2) 前端日志
echo 3) 数据库日志
echo 4) 所有日志
echo.
set /p choice="请输入选择 (1-4): "

if "%choice%"=="1" (
    type logs\backend.log | more
    pause
) else if "%choice%"=="2" (
    type logs\frontend.log | more
    pause
) else if "%choice%"=="3" (
    docker-compose logs postgres redis
    pause
) else if "%choice%"=="4" (
    docker-compose logs
    pause
) else (
    call :log_error "无效选择"
)
goto :eof

:: 主程序
:main
set "command=%1"
if "%command%"=="" set "command=start"

if "%command%"=="start" (
    call :start_all_services
) else if "%command%"=="stop" (
    call :stop_services
) else if "%command%"=="status" (
    call :show_status
) else if "%command%"=="logs" (
    call :show_logs
) else if "%command%"=="help" (
    call :show_help
) else if "%command%"=="--help" (
    call :show_help
) else if "%command%"=="-h" (
    call :show_help
) else (
    call :log_error "未知命令: %command%"
    call :show_help
    pause
    exit /b 1
)

goto :eof

:: 运行主程序
call :main %*