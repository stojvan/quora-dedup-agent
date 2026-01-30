# Quora Question Pair Deduplication Agent

An [A2A (Agent-to-Agent)](https://a2a-protocol.org/latest/) agent that predicts whether two questions are semantically equivalent (duplicates). The agent uses an LLM to analyze question pairs and returns a binary prediction with justification.

## Features

- **Semantic Analysis**: Uses LLM reasoning to determine if two questions ask the same thing
- **Structured Output**: Returns JSON with prediction (0/1) and textual justification
- **A2A Protocol**: Fully compliant with A2A standards for agent interoperability
- **Flexible LLM Backend**: Supports any LiteLLM-compatible model (OpenAI, Ollama, etc.)

## Project Structure

```
src/
├─ server.py      # A2A server setup and agent card configuration
├─ executor.py    # A2A request handling and task management
├─ agent.py       # Core deduplication logic using LLM
├─ schemas.py     # Pydantic models for input/output validation
└─ messenger.py   # A2A messaging utilities
tests/
└─ test_agent.py  # Agent tests
Dockerfile        # Docker configuration
pyproject.toml    # Python dependencies
```

## How It Works

1. **Input**: Receives a JSON object with two questions:
   ```json
   {"question1": "What is the weather today?", "question2": "How's the weather?"}
   ```

2. **Processing**: The agent sends both questions to an LLM with a specialized prompt for duplicate detection

3. **Output**: Returns a structured response:
   ```json
   {
     "justification": "Different formulations of asking about weather prognosis for today.",
     "prediction": 1
   }
   ```
   - `prediction`: `1` for duplicate, `0` for not duplicate
   - `justification`: Explanation of the decision

## Configuration

The agent can be configured via environment variables:

- `BASE_URL`: LLM API base URL (default: `http://localhost:11434/v1` for Ollama)
- `API_KEY`: API key for the LLM service (default: `ollama_doesnt_need_it`)
- `MODEL`: Model to use (default: `openai/gpt-oss:20b`)

## Running Locally

```bash
# Install dependencies
uv sync

# (Optional) Configure LLM settings
export BASE_URL="http://localhost:11434/v1"
export MODEL="openai/gpt-oss:20b"

# Run the server (default: http://127.0.0.1:9010)
uv run src/server.py

# Or specify custom host/port
uv run src/server.py --host 0.0.0.0 --port 8080
```

## Running with Docker

```bash
# Build the image
docker build -t quora-dedup-agent .

# Run the container
docker run -p 9010:9010 quora-dedup-agent

# Or with custom environment variables
docker run -p 9010:9010 \
  -e BASE_URL="https://api.openai.com/v1" \
  -e API_KEY="your-api-key" \
  -e MODEL="gpt-4" \
  quora-dedup-agent
```

## Testing

Run A2A conformance tests against your agent:

```bash
# Install test dependencies
uv sync --extra test

# Start the agent in one terminal
uv run src/server.py

# In another terminal, run tests
uv run pytest --agent-url http://localhost:9010
```

### Example Test Request

You can test the agent manually by sending a POST request to the A2A endpoint:

```bash
curl -X POST http://localhost:9010/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "message": {
      "parts": [{
        "text": "{\"question1\": \"What is the capital of France?\", \"question2\": \"What is the capital city of France?\"}"
      }]
    }
  }'
```

## Use Cases

This agent is designed for:

- **Question deduplication**: Identify duplicate questions in Q&A platforms (like Quora, Stack Overflow)
- **Search query clustering**: Group similar search queries together
- **Content moderation**: Detect repeated questions to reduce redundancy
- **Data cleaning**: Merge duplicate entries in question datasets

## Publishing

The repository includes a GitHub Actions workflow that automatically builds, tests, and publishes a Docker image to GitHub Container Registry.

**Configuration**: Add LLM credentials in Settings → Secrets and variables → Actions → Repository secrets:
- `BASE_URL`
- `API_KEY`
- `MODEL`

**Deployment**:
- **Push to `main`** → publishes `latest` tag:
  ```
  ghcr.io/stojvan/quora-dedup-agent:latest
  ```

- **Create a git tag** (e.g. `git tag v1.0.0 && git push origin v1.0.0`) → publishes version tags:
  ```
  ghcr.io/stojvan/quora-dedup-agent:1.0.0
  ghcr.io/stojvan/quora-dedup-agent:1
  ```

## License

This project uses the A2A protocol for agent interoperability. See [a2a-protocol.org](https://a2a-protocol.org/latest/) for more information.
