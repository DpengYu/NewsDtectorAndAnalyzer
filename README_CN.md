# NewsDetector - AI驱动的爆款内容检测平台

一个全面的多社交媒体平台内容监控和分析平台，使用AI技术预测内容爆款潜力。

## ✨ 功能特性

- **🌐 多平台支持**: 监控YouTube、Reddit、微博、抖音和微信视频号的内容
- **🤖 AI分析**: 使用GLM-4.5V AI模型分析内容爆款潜力
- **📊 实时仪表盘**: 监控内容趋势和分析数据
- **📧 邮件通知**: 接收高潜力爆款内容的每日摘要
- **⏰ 定时任务**: 自动化内容抓取和分析
- **👥 用户管理**: 安全的用户认证和权限管理
- **🔧 系统设置**: 灵活的平台配置和API管理
- **📈 数据可视化**: 直观的图表和统计分析

## 🏗️ 技术架构

- **后端**: FastAPI (Python 3.12) + PostgreSQL + Redis
- **前端**: Next.js 14 + React 18 + TailwindCSS
- **AI分析**: ZhipuAI GLM-4.5V 多模态内容分析
- **部署**: Docker容器化 + docker-compose编排

## 🚀 快速开始

### 系统要求

- Docker 和 Docker Compose
- Node.js 18+ (本地开发)
- Python 3.12+ (本地开发)

### 环境配置

1. 克隆项目：
```bash
git clone <repository-url>
cd NewsDetector
```

2. 复制环境变量配置：
```bash
cp .env.example .env
```

3. 编辑 `.env` 文件，填入你的实际配置：
   - 添加你的ZhipuAI API密钥
   - 配置邮件设置以启用通知功能
   - 更新安全密钥

### Docker方式运行

1. 构建并启动所有服务：
```bash
docker-compose up --build
```

2. 应用将在以下地址可用：
   - 前端界面: http://localhost:3000
   - 后端API: http://localhost:8000
   - API文档: http://localhost:8000/docs

### 本地开发

#### 后端开发

1. 进入后端目录：
```bash
cd backend
```

2. 创建虚拟环境：
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. 安装依赖：
```bash
pip install -r requirements.txt
```

4. 设置数据库（使用Docker运行PostgreSQL）：
```bash
docker-compose up postgres redis -d
```

5. 运行数据库迁移：
```bash
alembic upgrade head
```

6. 启动后端服务：
```bash
uvicorn app.main:app --reload
```

#### 前端开发

1. 进入前端目录：
```bash
cd frontend
```

2. 安装依赖：
```bash
npm install
```

3. 启动开发服务器：
```bash
npm run dev
```

## ⚙️ 配置指南

### 平台API密钥配置

要启用从平台抓取真实数据，你需要配置相应的API密钥：

1. **YouTube**: Google Cloud Console - YouTube Data API v3
2. **Reddit**: Reddit应用控制台 - 创建OAuth2应用
3. **微博/微信**: 申请开发者访问权限
4. **抖音**: 申请商业API访问权限

### AI服务配置

平台使用ZhipuAI GLM-4.5V进行内容分析。访问[ZhipuAI](https://open.bigmodel.cn/)注册获取API密钥。

### 邮件通知配置

在环境文件中配置SMTP设置以启用邮件通知：
- Gmail: 为启用2FA的账户使用应用专用密码
- 其他提供商: 相应更新SMTP设置

## 📚 API文档

后端服务启动后，访问 http://localhost:8000/docs 获取交互式API文档。

### 主要接口

- `POST /api/v1/auth/login` - 用户认证
- `GET /api/v1/platforms` - 平台源管理
- `GET /api/v1/contents` - 内容浏览
- `POST /api/v1/ai/analyze/{content_id}` - AI内容分析
- `GET /api/v1/tasks/logs` - 任务执行日志

## 🗄️ 数据库结构

应用使用PostgreSQL数据库，主要包含以下表：

- `users` - 用户账户和认证信息
- `platform_sources` - 平台监控配置
- `content_items` - 抓取的内容数据
- `ai_analyses` - AI分析结果
- `task_logs` - 定时任务执行日志

## 🚀 部署指南

### 生产环境部署

1. 设置生产环境变量
2. 使用Docker构建和部署：
```bash
docker-compose -f docker-compose.yml up --build -d
```

3. 设置反向代理(nginx)处理SSL终端
4. 配置域名和SSL证书
5. 设置监控和日志

### 扩展部署

- 使用Docker Swarm或Kubernetes进行扩容
- 配置Redis集群实现分布式任务队列
- 设置数据库副本保证高可用性
- 配置CDN加速前端静态资源

## 🔍 监控和维护

### 健康检查

- 后端健康检查: `GET /health`
- 通过任务日志进行应用监控
- 数据库健康监控

### 数据管理

- 基于保留策略自动清理数据
- 数据库备份和时间点恢复
- 日志轮转和归档

## 🔒 安全考虑

- 生产环境中更改默认安全密钥
- 为所有通信启用SSL/TLS
- 对API端点实施速率限制
- 定期安全更新和漏洞扫描
- 安全的API密钥管理

## 🛠️ 故障排除

### 常见问题

1. **数据库连接**: 确保PostgreSQL运行且可访问
2. **Redis连接**: 验证Redis服务正常
3. **API密钥**: 检查所有必需的API密钥是否已配置
4. **权限问题**: 确保卷挂载有适当的文件权限

### 日志查看

检查各服务日志：
```bash
docker-compose logs [service_name]
```

## 📖 使用指南

### 基本使用流程

1. **登录系统**: 使用邮箱和密码登录
2. **配置监控源**: 在平台设置中添加要监控的关键词和平台
3. **查看仪表盘**: 实时监控抓取的内容和分析结果
4. **分析结果**: 查看AI对内容的爆款潜力分析
5. **接收通知**: 配置邮件通知接收每日摘要

### 高级功能

- **批量分析**: 一次分析多个内容
- **数据清理**: 定期清理过期数据
- **系统设置**: 配置AI模型和API密钥
- **任务监控**: 查看定时任务执行状态

## 🤝 贡献指南

1. Fork 项目仓库
2. 创建功能分支
3. 进行更改
4. 如适用，添加测试
5. 提交Pull Request

## 📄 许可证

本项目采用MIT许可证 - 详见LICENSE文件。

## 💬 技术支持

如需支持和提问，请在仓库中创建issue或联系开发团队。

---

## 📞 联系方式

- 项目地址: [GitHub Repository]
- 问题反馈: [GitHub Issues]
- 邮箱联系: [your-email@example.com]

---

**⭐ 如果这个项目对你有帮助，请给我们一个星标！**