# OpenAI Agent SDK API

A production-ready FastAPI server for the OpenAI Agent SDK, exposing the Hippocket Email Composer workflow as a REST API.

## Features

- 🚀 **FastAPI** - Modern, high-performance Python web framework
- 🤖 **OpenAI Agent SDK** - Integration with OpenAI's agent-based workflow system
- 📝 **Email Composer Workflow** - Re-engagement email generation for customers
- 🐳 **Docker Support** - Production-ready containerization
- 📚 **API Documentation** - Auto-generated Swagger UI and ReDoc
- ✅ **Testing** - Pytest with async support

## Project Structure

```
openai-chatsdk/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration and settings
│   ├── api/
│   │   ├── routes/
│   │   │   ├── workflow.py     # Workflow API endpoints
│   │   │   └── health.py       # Health check endpoint
│   │   └── dependencies.py     # API dependencies
│   ├── core/
│   │   ├── logging.py          # Logging configuration
│   │   └── exceptions.py       # Custom exceptions
│   ├── models/
│   │   └── schemas.py          # Pydantic request/response models
│   └── services/
│       └── agents/
│           ├── email_composer.py   # Agent definitions
│           └── workflow.py         # Workflow execution logic
├── tests/                      # Test suite
├── .env.example                # Environment variables template
├── Dockerfile                  # Docker configuration
├── docker-compose.yml          # Docker Compose configuration
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Quick Start

### Prerequisites

- Python 3.11+
- OpenAI API Key

### Installation

1. **Clone the repository**
   ```bash
   cd openai-chatsdk
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # or
   venv\Scripts\activate  # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

5. **Run the server**
   ```bash
   uvicorn app.main:app --reload
   ```

6. **Access the API**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc
   - Health Check: http://localhost:8000/api/v1/health

## API Endpoints

### Health Check
```
GET /api/v1/health
```

### Run Workflow
```
POST /api/v1/workflow/run
Content-Type: application/json

{
  "input_as_text": "Customer Name: John\nItem Name: Steel Blue Argyle boots\nDate: 1 year ago\nNew Collection URL: https://hippocket.com/new\nLocation: HP Toowoomba"
}
```

**Response:**
```json
{
  "success": true,
  "output_text": "Hi John,\nHope you've been well!...",
  "message": "Workflow executed successfully"
}
```

## Docker Deployment

### Build and Run
```bash
docker-compose up --build
```

### Development Mode (with hot reload)
```bash
docker-compose --profile dev up api-dev
```

## Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest tests/ -v
```

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | Yes | - | OpenAI API key |
| `DEBUG` | No | `false` | Enable debug mode |
| `LOG_LEVEL` | No | `INFO` | Logging level |
| `HOST` | No | `0.0.0.0` | Server host |
| `PORT` | No | `8000` | Server port |
| `CORS_ORIGINS` | No | `["http://localhost:3000"]` | Allowed CORS origins |

## License

MIT
