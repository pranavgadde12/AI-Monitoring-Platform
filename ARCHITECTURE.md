# AI Ops Copilot - Architecture & Design

## System Overview

AI Ops Copilot is a production-grade AI platform for intelligent log analysis, anomaly detection, and debugging assistance using Claude LLM.

## Architecture Layers

### 1. Presentation Layer (Frontend)
- **Framework**: Next.js 14 with React 18
- **Styling**: TailwindCSS
- **Data Visualization**: Recharts
- **State Management**: React hooks + localStorage
- **API Client**: Axios with interceptors

**Key Components:**
- Authentication pages (Login/Signup)
- Dashboard with key metrics
- Log explorer with filtering
- Chat interface for AI conversations
- Metrics visualization
- Real-time incident alerts

### 2. API Layer (FastAPI Backend)
- **Framework**: FastAPI on Uvicorn
- **Authentication**: JWT-based
- **Rate Limiting**: Ready for implementation
- **CORS**: Configured for cross-origin requests

**Core Endpoints:**
```
/api/auth      - Authentication (signup, login)
/api/logs      - Log ingestion & retrieval
/api/chat      - AI chat interactions
/api/metrics   - Metrics tracking  
/api/incidents - Incident detection
```

### 3. Business Logic Layer

#### Authentication Service
- User registration with validation
- JWT token generation/validation
- Password hashing with bcrypt
- Token expiration management

#### Log Service
- Structured log ingestion
- Metadata tracking (trace_id, span_id)
- Log filtering and search
- AI analysis triggering

#### AI Service (Claude Integration)
- **Capabilities:**
  - Error log analysis
  - Root cause detection
  - Fix suggestions with confidence scores
  - Context-aware chat responses
  
**Key Features:**
- Prompt engineering for consistent outputs
- Structured JSON response parsing
- Token usage tracking
- Error recovery mechanisms

#### Metrics Service
- Time-series data storage
- Aggregation and statistics
- Dashboard overview generation
- Anomaly detection triggers

#### Incident Detection
- Automatic incident creation from critical logs
- Severity classification
- Resolution tracking
- Alert generation

### 4. Data Layer

**PostgreSQL (Primary Database)**
- User accounts with role-based access
- Log storage with full-text search capability
- Chat conversation history
- Incident tracking
- Metrics time-series
- AI evaluation data

**Schema Highlights:**
```sql
Users          - Authentication & authorization
Logs          - Incoming logs with metadata
ChatMessages  - Conversation history
AIAnalyses    - AI-generated insights
Metrics       - System metrics (latency, throughput, etc.)
Incidents     - Detected anomalies
AIEvaluations - LLM performance tracking
```

**Redis (Cache Layer)**
- Session caching
- Rate limit tracking
- Transient data storage
- Chat context caching

### 5. Observability Layer

**Request Tracing:**
```
TracingContext {
  trace_id    - Unique request identifier
  span_id     - Sub-request identifier
  timestamps  - Performance tracking
  metadata    - Custom attributes
}
```

**Metrics Collected:**
- API response times
- AI analysis latency
- Token usage (input/output)
- Error rates
- Cache hit/miss ratios

**Monitoring Points:**
- Log ingestion
- AI analysis
- Chat responses
- Database queries
- External API calls (Claude)

## Data Flow

### Log Ingestion Flow
```
Client POST /api/logs/ingest
    ↓
Validate input + Generate trace_id
    ↓
Store in PostgreSQL
    ↓
[If ERROR/CRITICAL]
├─ Trigger AI Analysis
│  ├─ Extract context from related logs
│  ├─ Call Claude API
│  ├─ Parse analysis results
│  └─ Store analysis record
│
└─ Check for incidents
   ├─ Create incident record
   └─ Send alerts (future)
    ↓
Return log record + trace_id
```

### Chat Flow
```
Client POST /api/chat/message
    ↓
Store user message in DB
    ↓
Fetch conversation history
    ↓
Retrieve relevant logs (context)
    ↓
Call Claude API with:
  - System prompt (expert advisor)
  - Conversation history
  - Log context
    ↓
Track metrics:
  - Tokens used
  - Response time
  - Model version
    ↓
Store assistant message + evaluation
    ↓
Return response + metadata
```

### Dashboard Flow
```
GET /api/metrics/dashboard/overview
    ↓
Query PostgreSQL (last 24h):
  - Total logs
  - Error count
  - Active services
  - Latest latency
  - Latest throughput
    ↓
Query incidents:
  - Total
  - Unresolved
  - Critical
  - Resolution rate
    ↓
Aggregate + format response
    ↓
Return JSON
```

## Performance Considerations

### Database Optimization
- Indexed queries on: service_name, timestamp, level
- Connection pooling (SQLAlchemy)
- Query result caching in Redis
- Batch inserts for bulk logging

### API Response Times
- Log ingestion: < 100ms (cached responses)
- Dashboard load: < 500ms (aggregated queries)
- AI analysis: < 2s (Claude API dependent)
- Chat response: < 3s (streaming ready)

### Scalability
- Stateless backend design
- Horizontal scaling ready
- Database replication ready
- Redis Sentinel for HA

## Security Architecture

### Authentication
```
User Credentials
    ↓
Validation + Hashing
    ↓
JWT Token Generation
    ↓
Token stored in HTTP-only cookie (frontend localStorage for demo)
    ↓
Requests include Authorization: Bearer <token>
```

### API Security
- HTTPS enforcement (production)
- CORS configuration with allowed origins
- Rate limiting (ready to implement)
- Input validation with Pydantic
- SQL injection prevention (ORM)
- XSS protection via React

### Data Protection
- Password hashing: bcrypt (12 rounds)
- Secrets management: environment variables
- Database encryption at rest (cloud provider)
- Sensitive data masking in logs

## Integration Points

### Claude API
- **Endpoint**: anthropic.com
- **Model**: claude-3-5-sonnet-20241022
- **Key features**: Multimodal, 200K context window
- **Error handling**: Retry mechanism with exponential backoff
- **Cost tracking**: Token counting for monitoring

### Database (PostgreSQL)
- **Connection String**: `postgresql://user:password@host:port/db`
- **Pool Size**: Configurable (default: 10)
- **SSL**: Ready for production setup

### Cache (Redis)
- **Connection String**: `redis://host:port/db`
- **TTL**: Configurable per key
- **Persistence**: Appendonly mode (RDB + AOF)

## Deployment Architecture

### Docker Compose (Local Development)
```yaml
Services:
  - PostgreSQL (5432)
  - Redis (6379)
  - Backend FastAPI (8000)
  - Frontend Next.js (3000)
```

### Cloud Deployment (Azure/GCP)
```
Load Balancer
    ↓
┌─────────────┬─────────────┐
│ Backend 1   │ Backend 2    │ (Replicas)
└─────────────┴─────────────┘
    ↓
┌─────────────┬─────────────┐
│ Frontend 1  │ Frontend 2   │ (Static + CDN)
└─────────────┴─────────────┘
    ↓
Cloud Database (Managed PostgreSQL)
Cloud Cache (Managed Redis)
```

## Environment Configuration

**Development**
- DEBUG=True
- JAEGER_ENABLED=False
- Database: Local PostgreSQL
- Cache: Local Redis

**Production**
- DEBUG=False
- JAEGER_ENABLED=True
- Database: Cloud-managed
- Cache: Cloud-managed
- SSL: Enforced
- CORS: Restricted origins

## Monitoring & Observability

### Metrics Collected
```
Application:
- Request rate (req/sec)
- Response time p50, p95, p99
- Error rate (%)
- API endpoints latency
- AI analysis time
- Token usage

Infrastructure:
- CPU usage
- Memory usage
- Disk I/O
- Database connection pool
- Cache hit rate

Business:
- Active users
- Logs processed
- AI accuracy (feedback)
- Incident detection rate
```

### Logging Strategy
```
Level   Examples
-----   --------
DEBUG   Function entry/exit, variable values
INFO    API requests, business events
WARN    Deprecated APIs, unusually high latency
ERROR   Failed operations, exceptions
```

### Alerting (Future)
```
Alert Conditions:
- Error rate > 5%
- Response time p99 > 5s
- AI analysis failure rate > 10%
- Database connection pool exhausted
- Cache miss rate > 50%
```

## Future Enhancements

### Phase 1 (Q1)
- [ ] Streaming AI responses
- [ ] Advanced search filters
- [ ] Export to PDF
- [ ] Email notifications

### Phase 2 (Q2)
- [ ] Multi-tenant support
- [ ] Custom AI models
- [ ] Workflow automation
- [ ] Slack integration

### Phase 3 (Q3)
- [ ] Vector search (Pinecone)
- [ ] Advanced RBAC
- [ ] API rate limiting
- [ ] Audit logging

## Testing Strategy

### Unit Tests
- Authentication logic
- Data validation
- AI response parsing
- Metric aggregation

### Integration Tests
- Database operations
- API endpoints
- Claude API calls
- Cache operations

### E2E Tests
- User signup flow
- Log ingestion → Analysis
- Chat conversation
- Dashboard rendering

### Load Tests
- 1000 concurrent users
- Log ingestion: 10K logs/sec
- Dashboard queries under load

---

**For deployment support, see: [README.md](../README.md)**
