# CLAUDE.md — 项目自动代码生成说明
本项目为 **爆款内容监测 + AI 多模态分析平台 DEMO**，支持：内容抓取、爆款判定、AI 分析、可视化配置前端、邮件推送。
后端运行在云服务器（Linux），前端为浏览器访问的 Web 面板。

---
# 1. 技术栈选型

## 1.1 后端技术栈（可直接生成代码）
- **Python 3.12**
- **FastAPI**（主后端框架）
- **Uvicorn/Gunicorn**（生产环境）
- **PostgreSQL**（数据库）
- **SQLAlchemy ORM + Alembic 迁移系统**
- **Redis**（定时任务调度锁、缓存）
- **Celery / APScheduler**（定时爬虫任务）
- **ZhipuAI GLM‑4.5V SDK**（多模态 AI 分析）
- **Pydantic v2**（数据模型）
- **FastAPI Users**（成熟的用户登录系统 JWT + OAuth2）
- **Python‑dotenv**（环境变量）
- **FastAPI Mailer / SMTP**（邮件推送）

## 1.2 前端技术栈（可直接生成代码）
- **Next.js 14（App Router）**
- **React 18**
- **TailwindCSS + shadcn/ui（标准可控 UI 组件库）**
- **Zustand（前端全局状态管理）**
- **SWR（请求缓存 & 实时刷新）**
- **Recharts（数据图表）**
- **Lucide Icons（图标）**
- **React Hook Form + Zod（表单校验）**

所有上述框架稳定成熟，适合 DEMO + 正式版本扩展。

---
# 2. 系统功能结构

## 2.1 DEMO 版本功能
- 平台列表配置（YouTube / Reddit / 微博 / 微信视频号 / 抖音）
- 自定义关键词监测
- 定时任务抓取数据（保证成本可控）
- AI 分析爆款程度（标题/封面/标签/视频/图片）
- 前端图表可视化
- 支持邮件推送“爆款摘要”
- 管理员可手动触发数据清理
- 任务日志可视化界面

## 2.2 正式版可扩展（预留）
- Webhook 推送
- 企业微信机器人推送
- 多账号登录
- 内容存档 Esk（可选）
- 服务器分布式部署

---
# 3. 后端项目结构（代码生成模板）
模型生成时必须严格保持目录结构。

```
backend/
├── app/
│   ├── core/
│   │   ├── config.py            # 全局配置、环境变量
│   │   ├── security.py          # JWT、密码加密
│   │   ├── scheduler.py         # APScheduler 任务
│   ├── db/
│   │   ├── base.py              # SQLAlchemy Base
│   │   ├── session.py           # DB Session
│   │   ├── init_db.py
│   ├── models/
│   │   ├── user.py
│   │   ├── platform_source.py
│   │   ├── content_item.py
│   │   ├── task_log.py
│   │   ├── ai_analysis.py
│   ├── schemas/
│   │   ├── user.py
│   │   ├── platform_source.py
│   │   ├── content_item.py
│   │   ├── task_log.py
│   │   ├── ai_analysis.py
│   ├── api/
│   │   ├── deps.py
│   │   ├── v1/
│   │   │   ├── auth.py
│   │   │   ├── platform.py
│   │   │   ├── content.py
│   │   │   ├── ai.py
│   │   │   ├── task.py
│   ├── services/
│   │   ├── fetcher_youtube.py
│   │   ├── fetcher_reddit.py
│   │   ├── fetcher_weibo.py
│   │   ├── fetcher_douyin.py
│   │   ├── fetcher_wechat_video.py
│   │   ├── ai_service.py
│   │   ├── push_service.py
│   ├── main.py
│   ├── workers/
│   │   ├── schedule_tasks.py
│   └── utils/
│       ├── http.py
│       ├── logger.py
│       ├── time.py
├── alembic/
├── alembic.ini
└── requirements.txt
```

---
# 4. 后端关键模块说明

## 4.1 数据抓取模块（fetcher）
每个平台一个独立文件，需包含：
```
fetch_latest(keyword, limit) -> List[ContentItem]
```

## 4.2 AI 分析模块
使用 GLM‑4.5V：
- 图像理解（封面预测）
- 视频理解（视频内容摘要）
- 文本理解（标题情绪、传播潜力）
- 输出统一结构：
```
{"score": 0-1, "summary": "...", "reasons": [...]}
```

## 4.3 推送模块
- 使用 SMTP 邮件
- 模板：HTML 格式爆款摘要

## 4.4 数据清理模块（管理员触发）
- 可配置保留天数
- 清理 content_item、ai_analysis、task_log

---
# 5. 数据库结构（必须实现）

## 5.1 表：User
| 字段 | 类型 | 说明 |
|------|------|------|
| id | int | 主键 |
| email | str | 登录账号 |
| hashed_password | str | 密码哈希 |
| is_active | bool | 状态 |
| created_at | datetime |

## 5.2 表：PlatformSource
| 字段 | 类型 | 说明 |
| id | int |
| platform | enum(youtube/reddit/weibo/douyin/wechat) |
| keyword | str |
| enabled | bool |
| created_at | datetime |

## 5.3 表：ContentItem
| 字段 | 类型 |
|------|------|
| id | int |
| platform | str |
| title | str |
| url | str |
| author | str |
| cover_url | str |
| publish_time | datetime |
| fetch_time | datetime |
| raw_data | JSON |

## 5.4 表：AIAnalysis
| 字段 | 类型 |
| id | int |
| content_id | int (FK) |
| score | float |
| summary | str |
| json_detail | JSON |
| created_at | datetime |

## 5.5 表：TaskLog
| 字段 | 类型 |
| task_name | str |
| status | enum(succeed/failed) |
| message | str |
| run_time | datetime |

---
# 6. 前端 UI 设计与交互（最终优化版）

必须使用 **Tailwind + shadcn/ui**，风格统一为：
- 信息密度高
- 明亮科技风
- 卡片化布局 + 阴影 + 圆角
- 色彩：蓝 / 紫（科技风）
- 图表全部用 Recharts

## 6.1 页面结构（必须实现）

### 6.1.1 登录页
- 采用 Card + 输入框 + lucide icons
- 支持 email + password 登录

### 6.1.2 仪表盘（/dashboard）
组件布局：
- 今日新增内容数（Card）
- 今日爆款数量（Card）
- 平台内容数量柱状图
- 最近爆款走向折线图

### 6.1.3 监测配置页（/platforms）
功能：
- 添加监测关键词（平台 + keyword + 启用）
- 表格展示当前配置
- 操作：启用、禁用、删除
- 验证 keyword 格式

### 6.1.4 内容列表页（/contents）
- 表格：标题 / 平台 / 时间 / URL
- 支持筛选（时间范围、平台）
- 点击进入“AI 分析详情页面”

### 6.1.5 AI 详情页（/ai/[id]）
结构：
- 内容标题 / 封面图
- 传播潜力评分（大号数字）
- AI 总结卡片
- 理由列表

### 6.1.6 推送配置页（/settings/push）
- 开关：每日推送
- 输入邮箱
- 时间选择器
- 测试推送按钮

### 6.1.7 系统管理页（/settings/system）
- AI模型选择及API key配置：默认为GLM-4.5V
- YouTube / Reddit / 微博 / 微信视频号 / 抖音 APIkey配置，以及各平台数据获取周期配置
- 数据保留天数输入框
- 清理按钮（需二次确认）
- 任务日志列表（最近 20 条）

---
# 7. API 接口定义（简化版）

```
POST /auth/login
GET  /platforms
POST /platforms
PUT  /platforms/{id}
DELETE /platforms/{id}

GET /contents?platform=&keyword=&time_range=
GET /contents/{id}

POST /ai/analyze/{content_id}
GET  /ai/{content_id}

GET /settings/push
POST /settings/push

POST /admin/clean
GET  /admin/tasks
```

---
# 8. 部署结构
使用 docker-compose：
- backend
- frontend
- postgres
- redis
- worker（schedule）

---
# 9. ClaudeCode 指令规范（必须遵守）

当需要生成代码时：
1. 严格按照本 CLAUDE.md 的目录结构生成
2. 所有配置必须写入 `.env` 文件
3. 数据库模型、接口、前端页面均需按本文件结构生成
4. 不得任意增加文件或改变命名
---

# 10、GLM‑4.5V 调用示例

## 文本理解示例

```python
from zai import ZhipuAiClient

client = ZhipuAiClient(api_key="your-api-key")
response = client.chat.completions.create(
    model="glm-4.5v",
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "file_url", "file_url": {"url": "https://cdn.bigmodel.cn/static/demo/demo2.txt"}},
                {"type": "file_url", "file_url": {"url": "https://cdn.bigmodel.cn/static/demo/demo1.pdf"}},
                {"type": "text", "text": "What are the files show about?"}
            ]
        }
    ],
    thinking={"type": "enabled"}
)
print(response.choices[0].message)
```

## 图片理解示例

```python
from zai import ZhipuAiClient

client = ZhipuAiClient(api_key="your-api-key")
response = client.chat.completions.create(
    model="glm-4.5v",
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "image_url","image_url": {"url": "https://cdn.bigmodel.cn/static/logo/register.png"}},
                {"type": "image_url","image_url": {"url": "https://cdn.bigmodel.cn/static/logo/api-key.png"}},
                {"type": "text","text": "What are the pics talk about?"}
            ]
        }
    ],
    thinking={"type": "enabled"}
)
print(response.choices[0].message)
```

## 视频理解示例

```python
from zai import ZhipuAiClient

client = ZhipuAiClient(api_key="your-api-key")
response = client.chat.completions.create(
    model="glm-4.5v",
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "video_url","video_url": {"url": "https://cdn.bigmodel.cn/agent-demos/lark/113123.mov"}},
                {"type": "text","text": "What are the video show about?"}
            ]
        }
    ],
    thinking={"type": "enabled"}
)
print(response.choices[0].message)
```

## 多模态 QA 示例（图 + 文）

```python
from zai import ZhipuAiClient

client = ZhipuAiClient(api_key="")  # 填写您自己的 APIKey
response = client.chat.completions.create(
    model="glm-4.5v",
    messages=[
        {
            "content": [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": "https://cloudcovert-1305175928.cos.ap-guangzhou.myqcloud.com/%E5%9B%BE%E7%89%87grounding.PNG"
                    }
                },
                {
                    "type": "text",
                    "text": "Where is the second bottle of beer from the right on the table?  Provide coordinates in [[xmin,ymin,xmax,ymax]] format"
                }
            ],
            "role": "user"
        }
    ],
    thinking={
        "type":"enabled"
    }
)
print(response.choices[0].message)
```

---

# 11、扩展与交付注意事项（面向正式产品）

* 平台抓取：生产版本建议优先使用官方 API 并申请企业级权限；对无法申请的（如视频号）评估合法合规的自动化方案或与平台洽谈数据接入。
* AI 模型：GLM-4.5V 的多模态能力强，正式版需评估调用成本和并发策略（缓存分析结果、限制长内容调用）。
* 隐私合规：抓取用户数据前需评估隐私与平台政策，应在数据存储、展示、分享上标注来源并允许数据删除。
* SLA 与可用性：生产部署需考虑多实例、负载均衡、日志归档与报警。

---


