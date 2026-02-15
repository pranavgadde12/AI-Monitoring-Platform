# AI Ops Copilot

AI-powered monitoring and debugging platform for DevOps teams. Analyze logs, detect anomalies, and get intelligent insights powered by Claude LLM.

## Features

✅ **AI-Powered Log Analysis** - Automatic error categorization and root cause detection  
✅ **Real-Time Chat Interface** - Ask questions about your logs and metrics  
✅ **Comprehensive Dashboard** - Monitor system health, errors, and incidents  
✅ **Metrics Tracking** - Visualize latency, throughput, and error rates  
✅ **Incident Detection** - Automatic anomaly detection and alerts  
✅ **Observability Layer** - Request tracing and performance monitoring  
✅ **Production Ready** - Scalable architecture with Docker deployment  

## Technology Stack

**Backend:**
- Python 3.11 + FastAPI
- PostgreSQL for data persistence
- Redis for caching
- Claude API for AI analysis
- OpenTelemetry for observability

**Frontend:**
- Next.js 14 with React 18
- TailwindCSS for styling
- Recharts for data visualization
- TypeScript for type safety

**DevOps:**
- Docker & Docker Compose
- GitHub Actions (CI/CD ready)
- Cloud deployment ready (Azure/GCP compatible)

## Quick Start

### 1. Clone and Setup

\`\`\`bash
git clone <repo-url>
cd project
cp backend/.env.example backend/.env
\`\`\`

### 2. Set Environment Variables

\`\`\`bash
# Edit backend/.env
CLAUDE_API_KEY=sk-ant-xxxx
SECRET_KEY=your-secret-key
\`\`\`

### 3. Run with Docker Compose

\`\`\`bash
docker-compose up
\`\`\`

**Backend:** http://localhost:8000  
**Frontend:** http://localhost:3000  
**API Docs:** http://localhost:8000/docs

### 4. Create Account

- Go to http://localhost:3000
- Sign up with your credentials
- Start ingesting logs!

## Local Development (Without Docker)

### Backend

\`\`\`bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt

# Setup database (requires PostgreSQL running)
# Set DATABASE_URL environment variable first

# Run
uvicorn main:app --reload
\`\`\`

### Frontend

\`\`\`bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
\`\`\`

## API Endpoints

### Authentication
- `POST /api/auth/signup` - Create account
- `POST /api/auth/login` - Login (returns JWT)
- `GET /api/auth/me` - Get current user

### Logs
- `POST /api/logs/ingest` - Ingest new log
- `GET /api/logs/` - List logs (with filtering)
- `GET /api/logs/{id}` - Get single log
- `GET /api/logs/{id}/analysis` - Get AI analysis
- `GET /api/logs/stats/summary` - Get log statistics

### Chat
- `POST /api/chat/message` - Send message (gets AI response)
- `GET /api/chat/conversations/{id}` - Get chat history
- `POST /api/chat/feedback/{message_id}` - Submit feedback

### Metrics
- `POST /api/metrics/` - Record metric
- `GET /api/metrics/` - List metrics
- `GET /api/metrics/dashboard/overview` - Dashboard summary
- `GET /api/metrics/timeseries` - Get time-series data

### Incidents
- `GET /api/incidents/` - List incidents
- `GET /api/incidents/stats/count` - Incident statistics

## Test Data

To populate with sample data:

\`\`\`bash
curl -X POST http://localhost:8000/api/logs/ingest \\
  -H "Content-Type: application/json" \\
  -d '{
    "service_name": "api-service",
    "level": "ERROR",
    "message": "Connection timeout: Failed to connect to database",
    "metadata": {"timeout": 30000}
  }'
\`\`\`

## Architecture

\`\`\`
Frontend (Next.js)
      ↓
API Gateway (FastAPI)
      ↓
├─ Auth Service
├─ Log Service
├─ Chat Service (Claude API)
├─ Metrics Service
└─ Incident Detection
      ↓
┌─────────────────┐
│  PostgreSQL     │
│  Redis (Cache)  │
└─────────────────┘
\`\`\`

## Key Features Deep Dive

### 1. Log Ingestion & AI Analysis

Logs are automatically analyzed using Claude:
- Error summarization
- Root cause detection
- Suggested fixes
- Confidence scoring

### 2. Real-Time Chat

Ask questions about your system:
- "Why did my API fail?"
- "Explain this error log"
- "What's causing high latency?"

### 3. Observability

Built-in tracing:
- Request IDs (trace_id)
- Span tracking
- Performance metrics
- AI response mining

### 4. LLM Evaluation

Track AI performance:
- Token usage
- Response latency
- User feedback
- Accuracy metrics

## Deployment

### Docker Compose (Development)
\`\`\`bash
docker-compose up --build
\`\`\`

### Production Deployment

#### Azure
\`\`\`bash
# Using Azure Container Instances or App Service
az container create --resource-group mygroup \\
  --name ai-ops-copilot \\
  --image myregistry.azurecr.io/ai-ops-copilot
\`\`\`

#### GCP
\`\`\`bash
# Using Cloud Run
gcloud run deploy ai-ops-copilot \\
  --source . \\
  --platform managed
\`\`\`

## Project Structure

\`\`\`
project/
├── backend/
│   ├── app/
│   │   ├── models/       # SQLAlchemy models
│   │   ├── routes/       # API endpoints
│   │   ├── schemas/      # Pydantic schemas
│   │   ├── services/     # Business logic (AI service)
│   │   └── utils/        # Auth, tracing, etc.
│   ├── main.py          # FastAPI app
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/         # Next.js pages
│   │   ├── components/  # React components
│   │   └── lib/        # Utilities (API client)
│   └── package.json
└── docker-compose.yml
\`\`\`

## Performance

Response times (target):
- Log ingestion: < 100ms
- AI analysis: < 2s
- Chat response: < 3s
- Dashboard load: < 500ms

## Security

- JWT-based authentication
- Password hashing (bcrypt)
- HTTPS-ready configuration
- SQL injection prevention (SQLAlchemy)
- CORS enabled (configure for production)

## Future Enhancements

- [ ] Streaming AI responses
- [ ] Multi-tenant support
- [ ] Vector search for logs (Pinecone)
- [ ] Workflow automation
- [ ] Slack/Teams integration
- [ ] Custom alert rules
- [ ] Model fine-tuning
- [ ] Advanced RBAC

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Push and create a Pull Request

## License

MIT

## Support

For issues, questions, or suggestions:
- Open a GitHub issue
- Check documentation
- Review API docs at `/docs`

---

**Built with ❤️ for DevOps Engineers**
