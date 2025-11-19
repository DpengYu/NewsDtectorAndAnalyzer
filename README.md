# NewsDetector - AI-Powered Viral Content Detection Platform

A comprehensive platform for monitoring and analyzing viral content across multiple social media platforms using AI-powered analysis.

## Features

- **Multi-Platform Support**: Monitor content from YouTube, Reddit, Weibo, Douyin, and WeChat Video
- **AI Analysis**: Analyze content viral potential using GLM-4.5V AI model
- **Real-time Dashboard**: Monitor content trends and analytics
- **Email Notifications**: Receive daily digests of high-potential viral content
- **Scheduled Tasks**: Automated content fetching and analysis
- **User Management**: Secure authentication and user management

## Architecture

- **Backend**: FastAPI (Python 3.12) with PostgreSQL and Redis
- **Frontend**: Next.js 14 with React 18 and TailwindCSS
- **AI**: ZhipuAI GLM-4.5V for multi-modal content analysis
- **Deployment**: Docker containers with docker-compose

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.12+ (for local development)

### Environment Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd NewsDetector
```

2. Copy environment variables:
```bash
cp .env.example .env
```

3. Edit `.env` with your actual configuration:
   - Add your ZhipuAI API key
   - Configure email settings for notifications
   - Update security keys

### Running with Docker

1. Build and start all services:
```bash
docker-compose up --build
```

2. The application will be available at:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Local Development

#### Backend Development

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up database (run with Docker for PostgreSQL):
```bash
docker-compose up postgres redis -d
```

5. Run database migrations:
```bash
alembic upgrade head
```

6. Start the backend server:
```bash
uvicorn app.main:app --reload
```

#### Frontend Development

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

## Configuration

### Platform API Keys

To enable actual data fetching from platforms, you'll need to configure API keys:

1. **YouTube**: Google Cloud Console - YouTube Data API v3
2. **Reddit**: Reddit App Console - Create app for OAuth2
3. **Weibo/WeChat**: Apply for developer access
4. **Douyin**: Apply for business API access

### AI Service

The platform uses ZhipuAI GLM-4.5V for content analysis. Sign up at [ZhipuAI](https://open.bigmodel.cn/) to get your API key.

### Email Notifications

Configure SMTP settings in your environment file to enable email notifications:
- Gmail: Use App Password for 2FA-enabled accounts
- Other providers: Update SMTP settings accordingly

## API Documentation

Once the backend is running, visit http://localhost:8000/docs for interactive API documentation.

### Main Endpoints

- `POST /api/v1/auth/login` - User authentication
- `GET /api/v1/platforms` - Platform sources management
- `GET /api/v1/contents` - Content browsing
- `POST /api/v1/ai/analyze/{content_id}` - AI content analysis
- `GET /api/v1/tasks/logs` - Task execution logs

## Database Schema

The application uses PostgreSQL with the following main tables:

- `users` - User accounts and authentication
- `platform_sources` - Platform monitoring configurations
- `content_items` - Fetched content data
- `ai_analyses` - AI analysis results
- `task_logs` - Scheduled task execution logs

## Deployment

### Production Deployment

1. Set production environment variables
2. Build and deploy with Docker:
```bash
docker-compose -f docker-compose.yml up --build -d
```

3. Set up reverse proxy (nginx) for SSL termination
4. Configure domain and SSL certificates
5. Set up monitoring and logging

### Scaling

- Use Docker Swarm or Kubernetes for scaling
- Configure Redis clustering for distributed task queue
- Set up database replication for high availability
- Configure CDN for frontend static assets

## Monitoring and Maintenance

### Health Checks

- Backend health: `GET /health`
- Application monitoring through task logs
- Database health monitoring

### Data Management

- Automatic data cleanup based on retention policy
- Database backups and point-in-time recovery
- Log rotation and archival

## Security Considerations

- Change default security keys in production
- Enable SSL/TLS for all communications
- Implement rate limiting for API endpoints
- Regular security updates and vulnerability scanning
- Secure API key management

## Troubleshooting

### Common Issues

1. **Database Connection**: Ensure PostgreSQL is running and accessible
2. **Redis Connection**: Verify Redis service is operational
3. **API Keys**: Check that all required API keys are configured
4. **Permissions**: Ensure proper file permissions for volume mounts

### Logs

Check logs for each service:
```bash
docker-compose logs [service_name]
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please create an issue in the repository or contact the development team.