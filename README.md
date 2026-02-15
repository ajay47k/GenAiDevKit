# GenAI Devkit

A production-grade starter repository for GenAI projects using Python, FastAPI, and Google Gemini. This template provides a solid foundation for building GenAI applications with proper structure, testing, evaluation, and deployment capabilities.

## Features

- **FastAPI Service**: RESTful API with health checks and chat endpoints
- **Provider-Agnostic LLM Wrapper**: Designed for Gemini first, easily extensible to OpenAI, Anthropic, etc.
- **Prompt Versioning**: YAML-based prompt registry with version management
- **Structured Logging**: JSON logs with request tracking and secret redaction
- **Eval Harness**: Minimal but runnable evaluation framework with mock mode for CI
- **Docker Support**: Production-ready Dockerfile and docker-compose for local development
- **Testing**: pytest with contract tests and mock LLM support
- **CI/CD**: GitHub Actions workflow with lint, test, and eval checks
- **Type Hints**: Python 3.11+ with mypy support
- **Code Quality**: ruff for linting and formatting

## Tech Stack

- Python 3.11+
- FastAPI 0.104+
- Pydantic v2 (configuration and validation)
- pytest (testing)
- ruff (lint/format)
- mypy (type checking)
- python-json-logger (structured logging)
- google-generativeai (Gemini API)
- OpenTelemetry (minimal hooks for observability)
- Docker + docker-compose

## Quick Start

### Prerequisites

- Python 3.11+
- pip
- Docker (optional, for containerized deployment)
- Google Gemini API key (get from [Google AI Studio](https://aistudio.google.com/))

### 1. Clone and Setup

```bash
# Clone the repository
git clone https://github.com/ajay47k/GenAiDevKit.git genai-devkit
cd genai-devkit

# Create environment file
cp .env.example .env

# Edit .env and add your Gemini API key
# GEMINI_API_KEY=your-key-here
```

### 2. Install Dependencies

```bash
make install
```

This installs the package in development mode with all dependencies, including dev tools.

### 3. Run Locally

```bash
# Check environment configuration
make check-env

# Start the API server
make run
```

The API will be available at `http://localhost:8000`.

#### Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "ok",
  "request_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

#### Chat Endpoint

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "input": "What is machine learning?",
    "prompt_id": "chat/answer",
    "prompt_version": "v1",
    "temperature": 0.7
  }'
```

Response:
```json
{
  "output": "Machine learning is a subset of artificial intelligence...",
  "model": "gemini-1.5-flash",
  "provider": "gemini",
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "usage": {
    "input_tokens": 15,
    "output_tokens": 125
  },
  "latency_ms": 1250
}
```

### 4. Run Tests

```bash
# Run all tests
make test

# Run with coverage
pytest apps/api/tests/ -v --cov=apps/api --cov=libs/llm
```

### 5. Run Evaluation

```bash
# Run evaluation harness (uses mock LLM if no API key)
make eval

# Or locally with real Gemini (if GEMINI_API_KEY is set)
python evals/run.py --dataset evals/datasets/smoke_chat.jsonl
```

### 6. Linting and Formatting

```bash
# Check code quality
make lint

# Format code
make format

# Type checking
make type-check
```

## Docker Deployment

### Build Docker Image

```bash
make docker-build
```

### Run with Docker Compose

```bash
# Create .env file with your API key
cp .env.example .env
# Edit .env with your GEMINI_API_KEY

# Start container
make docker-up

# View logs
make docker-logs

# Stop container
make docker-down
```

The API will be available at `http://localhost:8000`.

## Project Structure

```
genai-devkit/
├── apps/
│   └── api/
│       ├── app/
│       │   ├── __init__.py
│       │   ├── main.py                    # FastAPI app factory
│       │   ├── routes/
│       │   │   ├── health.py             # Health check endpoint
│       │   │   └── chat.py               # Chat endpoint with prompt loading
│       │   ├── middleware/
│       │   │   └── request_id.py         # X-Request-ID propagation
│       │   └── core/
│       │       ├── config.py             # Pydantic Settings configuration
│       │       ├── logging.py            # JSON structured logging
│       │       └── telemetry.py          # OpenTelemetry hooks
│       └── tests/
│           ├── test_health.py            # Health endpoint tests
│           └── test_chat_contract.py     # Chat endpoint contract tests
├── libs/
│   └── llm/
│       ├── __init__.py
│       ├── client.py                     # BaseLLMClient abstract interface
│       ├── gemini_client.py             # Gemini implementation
│       ├── prompts.py                   # Prompt registry loader
│       ├── schemas.py                   # Pydantic models for requests/responses
│       └── errors.py                    # Custom exceptions
├── prompts/
│   ├── chat/
│   │   ├── answer_v1.yaml              # Chat prompt v1
│   │   └── answer_v2.yaml              # Chat prompt v2
│   └── extract/
│       └── json_extract_v1.yaml        # JSON extraction prompt
├── evals/
│   ├── __init__.py
│   ├── datasets/
│   │   └── smoke_chat.jsonl           # Smoke test dataset
│   ├── run.py                         # Evaluation harness runner
│   └── metrics.py                     # Simple evaluation metrics
├── scripts/
│   └── check_env.py                   # Environment validation script
├── docker/
│   └── Dockerfile                     # Multi-stage Docker build
├── .github/
│   └── workflows/
│       └── ci.yml                     # GitHub Actions CI workflow
├── pyproject.toml                     # Project config and dependencies
├── Makefile                           # Development commands
├── docker-compose.yml                 # Docker Compose configuration
├── .env.example                       # Environment variables template
└── README.md                          # This file
```

## Prompt Versioning

Prompts are stored in `/prompts` as YAML files and support versioning.

### Prompt File Format

```yaml
id: "chat/answer"
version: "v1"
system: "You are a helpful assistant..."
template: "{input}"
output_schema:
  type: "object"
  properties:
    answer:
      type: "string"
```

### Using Prompts

```python
from libs.llm import load_prompt

# Load prompt by ID and version
prompt = load_prompt("chat/answer", "v1")

# Render template with variables
rendered = prompt.render(input="What is AI?")

# Access system message
system_msg = prompt.system
```

### Adding New Prompts

1. Create YAML file in `/prompts/<category>/<name>_<version>.yaml`
2. Use in API by referencing `prompt_id` as `<category>/<name>` and `prompt_version` as `<version>`

Example: `/prompts/extract/json_extract_v1.yaml` → use with `prompt_id="extract/json_extract", prompt_version="v1"`

## LLM Provider Integration

### Current Implementation: Gemini

The wrapper uses Google's `google-generativeai` library.

```python
from libs.llm import create_llm_client

client = create_llm_client(
    provider="gemini",
    api_key="your-api-key",
    model="gemini-1.5-flash",
    timeout_seconds=60
)

result = await client.generate(
    prompt="Tell me a story",
    system="You are a storyteller",
    temperature=0.8
)
```

### Adding a New Provider (e.g., OpenAI)

1. Create `libs/llm/openai_client.py`:

```python
from libs.llm.client import BaseLLMClient, GenerateResult

class OpenAIClient(BaseLLMClient):
    async def generate(self, prompt, system=None, temperature=None, max_tokens=None):
        # Implementation here
        pass
    
    def health_check(self):
        return True
```

2. Update `libs/llm/__init__.py`:

```python
def create_llm_client(provider: str = "gemini", **kwargs):
    if provider == "gemini":
        return GeminiClient(...)
    elif provider == "openai":
        return OpenAIClient(...)
    else:
        raise LLMConfigError(f"Unknown provider: {provider}")
```

3. Add environment variables to `.env`:

```bash
OPENAI_API_KEY=your-key
OPENAI_MODEL=gpt-4
```

## Logging and Observability

### Structured JSON Logging

All logs are output as JSON to stdout with the following fields:

```json
{
  "timestamp": "2024-01-15T10:30:45.123Z",
  "level": "INFO",
  "name": "genai-api",
  "message": "Chat request completed",
  "service": "genai-api",
  "env": "local",
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "latency_ms": 1250,
  "provider": "gemini",
  "model": "gemini-1.5-flash"
}
```

### Request ID Tracking

Every request gets a unique `X-Request-ID` header that is:
- Generated automatically if not provided
- Propagated through all logs
- Included in responses
- Used for tracing and debugging

### Sensitive Data Redaction

Fields matching keywords like "key", "token", "secret", "password" are automatically redacted in logs:

```json
{
  "gemini_api_key": "***REDACTED***",
  "secret_value": "***REDACTED***"
}
```

### OpenTelemetry Hooks

Minimal OpenTelemetry instrumentation is included for future expansion:

```python
from apps.api.app.core.telemetry import get_telemetry_manager

telemetry = get_telemetry_manager(enabled=True)

@telemetry.trace_function("my_function")
async def my_function():
    pass
```

## Configuration

Configuration is managed via `pydantic-settings` with environment variables.

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `ENV` | `local` | Environment (local/dev/prod) |
| `LOG_LEVEL` | `INFO` | Logging level |
| `SERVICE_NAME` | `genai-api` | Service name in logs |
| `API_HOST` | `0.0.0.0` | API host |
| `API_PORT` | `8000` | API port |
| `LLM_PROVIDER` | `gemini` | LLM provider |
| `GEMINI_API_KEY` | `` | Google Gemini API key (required) |
| `GEMINI_MODEL` | `gemini-1.5-flash` | Gemini model |
| `GEMINI_TIMEOUT_SECONDS` | `60` | Request timeout |
| `TELEMETRY_ENABLED` | `false` | Enable OpenTelemetry |

### Using `.env` Files

```bash
# Local development
cp .env.example .env
# Edit .env with your values
```

The application automatically loads `.env` files using `pydantic-settings`.

## Evaluation Harness

The eval harness runs test cases and computes metrics.

### Dataset Format (JSONL)

```json
{"input": "What is AI?", "expected_contains": ["intelligence", "learning"], "prompt_id": "chat/answer", "prompt_version": "v1"}
{"input": "How do you code?", "expected_contains": ["programming"], "prompt_id": "chat/answer", "prompt_version": "v1"}
```

### Running Evaluations

```bash
# Real Gemini (with API key)
python evals/run.py --dataset evals/datasets/smoke_chat.jsonl

# Mock mode (CI, no API calls)
GEMINI_API_KEY="" python evals/run.py --dataset evals/datasets/smoke_chat.jsonl
```

### Metrics

- `non_empty`: Output is not empty
- `contains_expected`: Output contains all expected substrings

### Mock LLM

When `GEMINI_API_KEY` is not set, the harness uses a deterministic mock LLM that returns pre-set responses for testing purposes.

## Testing

### Running Tests

```bash
# All tests
make test

# Specific test file
pytest apps/api/tests/test_health.py -v

# With coverage
pytest apps/api/tests/ --cov=apps/api --cov=libs/llm --cov-report=html
```

### Test Coverage

- Health endpoint returns correct status and request_id
- Chat endpoint response schema (all required fields present)
- Request ID propagation through headers
- Prompt loading and rendering
- Error handling (404 for invalid prompts, etc.)
- Mock LLM functionality

## CI/CD

### GitHub Actions Workflow

The `.github/workflows/ci.yml` runs on every push and PR:

1. **Lint & Format**: ruff lint and format checks
2. **Type Checking**: mypy type validation
3. **Unit Tests**: pytest with coverage
4. **Evaluation**: Smoke test eval harness (mock mode)
5. **Docker Build**: Build and test Docker image

### Running Locally

```bash
# Simulate CI
make lint
make test
make eval

# Docker test
make docker-build
make docker-up
sleep 5
curl http://localhost:8000/health
make docker-down
```

## Development Workflow

### Setup Development Environment

```bash
git clone <repo> genai-devkit
cd genai-devkit
make install
```

### Make a Change

```bash
# Edit code in editors
vim apps/api/app/routes/chat.py

# Format and lint
make format
make lint

# Type check
make type-check

# Test
make test

# Evaluate
make eval
```

### Commit and Push

```bash
git add .
git commit -m "feat: add feature description"
git push

# CI runs automatically on GitHub
```

## Production Deployment

### Using Docker

```bash
# Build image
docker build -f docker/Dockerfile -t genai-api:v1.0.0 .

# Run with environment variables
docker run -p 8000:8000 \
  -e GEMINI_API_KEY=your-key \
  -e ENV=prod \
  -e LOG_LEVEL=INFO \
  genai-api:v1.0.0

# Or use docker-compose
docker-compose -f docker-compose.yml up
```

### Environment Configuration

For production:

```bash
ENV=prod
LOG_LEVEL=WARNING
GEMINI_TIMEOUT_SECONDS=30
TELEMETRY_ENABLED=true
```

## Troubleshooting

### Missing GEMINI_API_KEY

If `GEMINI_API_KEY` is not set:
- Tests use a mock LLM (all tests pass)
- Eval harness uses mock mode
- API calls will fail with 500 error in production

Solution: Set `GEMINI_API_KEY` in `.env`

### Import Errors

Make sure to install in development mode:

```bash
pip install -e ".[dev]"
```

And add the project root to PYTHONPATH if running scripts directly:

```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Docker Build Fails

Ensure you're in the root directory and have `pyproject.toml`:

```bash
cd genai-devkit
make docker-build
```

## Contributing

1. Create a feature branch: `git checkout -b feature/my-feature`
2. Follow code style: `make format`
3. Pass tests: `make test`
4. Pass lint: `make lint`
5. Submit PR

## License

MIT License - see LICENSE file for details

## Next Steps to Extend

1. **Add more LLM providers**: Implement `OpenAIClient`, `AnthropicClient`
2. **Enhance prompts**: Add domain-specific prompts and templates
3. **Expand evaluation**: Add more metrics, custom eval runners
4. **Add authentication**: Implement API key auth or OAuth
5. **Database integration**: Add persistence for conversations, prompts
6. **Caching**: Add Redis for prompt/response caching
7. **Rate limiting**: Add rate limit middleware
8. **Monitoring**: Integrate Datadog, New Relic, etc.
9. **Scaling**: Add horizontal scaling configuration for K8s
10. **Advanced logging**: Implement trace sampling, log aggregation

## Support

For issues or questions:
1. Check the README and code comments
2. Review test files for usage examples
3. Check GitHub issues
4. Open a new issue with details

---

**Happy building! 🚀**
