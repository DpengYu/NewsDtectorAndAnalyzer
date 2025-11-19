# 🚀 NewsDetector 启动指南

本文档介绍如何使用不同的一键启动脚本来快速启动NewsDetector平台。

## 📋 启动脚本概览

| 脚本文件 | 适用环境 | 说明 |
|---------|----------|------|
| `start.sh` | Linux/macOS | 本地开发环境，混合模式（Docker + 本地） |
| `start.bat` | Windows | 本地开发环境，混合模式（Docker + 本地） |
| `docker-start.sh` | Linux/macOS | 纯Docker容器化部署 |

## 🎯 推荐使用方式

### 生产环境
**推荐使用** `docker-start.sh` - 纯容器化部署，环境一致性最好

### 开发环境
**推荐使用** `start.sh` 或 `start.bat` - 混合模式，便于调试和开发

---

## 🔧 方式一：Docker容器化启动 (推荐)

### 适用场景
- 生产环境部署
- 一致性要求高的环境
- 不想安装本地Python/Node.js环境

### 使用方法
```bash
# 克隆项目
git clone https://github.com/DpengYu/NewsDtectorAndAnalyzer.git
cd NewsDtectorAndAnalyzer

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件配置API密钥

# 一键启动
./docker-start.sh
```

### 功能特性
✅ **完全容器化** - 所有服务都在Docker容器中运行
✅ **环境隔离** - 不污染本地开发环境
✅ **一键部署** - 包括数据库、缓存、前后端、后台任务
✅ **健康检查** - 自动验证服务启动状态
✅ **日志管理** - 统一的日志查看和管理
✅ **资源监控** - 容器状态和资源使用监控

### 常用命令
```bash
# 启动所有服务
./docker-start.sh start

# 停止服务
./docker-start.sh stop

# 重启服务
./docker-start.sh restart

# 查看日志
./docker-start.sh logs

# 查看服务状态
./docker-start.sh status

# 重新构建镜像
./docker-start.sh build

# 清理资源
./docker-start.sh cleanup

# 更新服务
./docker-start.sh update
```

---

## 💻 方式二：本地开发启动

### 适用场景
- 开发和调试
- 需要修改源代码
- 希望看到实时编译效果

### Linux/macOS 使用方法
```bash
# 克隆项目
git clone https://github.com/DpengYu/NewsDtectorAndAnalyzer.git
cd NewsDtectorAndAnalyzer

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件

# 一键启动
./start.sh
```

### Windows 使用方法
```cmd
# 克隆项目
git clone https://github.com/DpengYu/NewsDtectorAndAnalyzer.git
cd NewsDtectorAndAnalyzer

# 配置环境变量
copy .env.example .env
# 编辑 .env 文件

# 双击运行或在命令行执行
start.bat
```

### 功能特性
✅ **本地开发** - 前后端在本地运行，便于调试
✅ **数据库容器化** - PostgreSQL和Redis使用Docker
✅ **热重载** - 代码修改后自动重载
✅ **虚拟环境** - Python使用独立的虚拟环境
✅ **依赖管理** - 自动安装和管理依赖包

### 常用命令
```bash
# 启动服务
./start.sh start

# 停止服务
./start.sh stop

# 重启服务
./start.sh restart

# 查看日志
./start.sh logs

# 查看状态
./start.sh status
```

---

## 🌐 访问地址

启动成功后，你可以通过以下地址访问：

| 服务 | 地址 | 说明 |
|------|------|------|
| **前端界面** | http://localhost:3000 | 用户Web界面 |
| **后端API** | http://localhost:8000 | REST API接口 |
| **API文档** | http://localhost:8000/docs | Swagger交互式文档 |
| **数据库** | localhost:5432 | PostgreSQL数据库 |
| **Redis缓存** | localhost:6379 | Redis缓存服务 |

---

## 📝 首次启动配置

### 1. 环境变量配置
```bash
# 复制配置文件
cp .env.example .env

# 必须配置的项目
ZHIPU_API_KEY=your-zhipu-api-key-here
SECRET_KEY=your-super-secret-key-change-this

# 可选配置（邮件通知）
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
EMAIL_FROM=your-email@gmail.com
```

### 2. 获取API密钥

#### ZhipuAI API密钥
1. 访问 [ZhipuAI官网](https://open.bigmodel.cn/)
2. 注册账号并登录
3. 创建应用获取API密钥
4. 将密钥填入 `.env` 文件的 `ZHIPU_API_KEY`

#### 平台API密钥（可选）
- **YouTube**: Google Cloud Console申请YouTube Data API v3
- **Reddit**: Reddit开发者控制台创建OAuth2应用
- **微博/抖音/微信**: 申请相应的开发者权限

### 3. 验证启动
```bash
# 检查所有服务状态
curl http://localhost:8000/health
curl http://localhost:3000

# 查看容器状态（Docker方式）
docker-compose ps

# 查看服务日志
./start.sh logs  # 本地方式
./docker-start.sh logs  # Docker方式
```

---

## 🔧 故障排除

### 常见问题

#### 1. Docker相关
```bash
# Docker服务未启动
sudo systemctl start docker  # Linux
# 或启动Docker Desktop        # Windows/macOS

# 端口占用
netstat -tulpn | grep :3000  # Linux
netstat -ano | findstr :3000 # Windows

# 清理Docker资源
docker system prune -a
```

#### 2. Python相关
```bash
# 虚拟环境问题
rm -rf backend/venv
./start.sh start  # 重新创建

# 依赖安装失败
pip install --upgrade pip
pip install -r backend/requirements.txt
```

#### 3. Node.js相关
```bash
# 清理npm缓存
npm cache clean --force

# 重新安装依赖
rm -rf frontend/node_modules
npm install
```

#### 4. 数据库连接
```bash
# 检查数据库状态
docker-compose exec postgres pg_isready -U newsdetector_user

# 重新初始化数据库
docker-compose down postgres
docker volume rm newsdetector_postgres_data
docker-compose up postgres
```

### 日志文件位置

#### Docker方式
```bash
# 查看所有日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres
```

#### 本地方式
```bash
# 日志文件位置
logs/backend.log    # 后端日志
logs/frontend.log   # 前端日志
```

---

## 📊 性能优化

### 1. Docker方式优化
```bash
# 限制容器资源使用
docker-compose up -d --scale backend=2

# 使用Docker Swarm进行集群部署
docker swarm init
docker stack deploy -c docker-compose.yml newsdetector
```

### 2. 本地方式优化
```bash
# 使用uWSGI或Gunicorn部署后端
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker

# 使用PM2管理Node.js进程
npm install -g pm2
pm2 start frontend/server.js
```

---

## 🎉 启动完成

启动成功后，你将看到：

1. **🌐 Web界面** - 访问 http://localhost:3000
2. **📚 API文档** - 访问 http://localhost:8000/docs
3. **🔧 管理后台** - 注册登录后使用完整功能
4. **📊 实时监控** - 查看内容抓取和分析状态
5. **📧 智能通知** - 配置邮件接收爆款内容提醒

现在开始你的AI爆款内容检测之旅吧！🚀