# Super Prompt

**Super Prompt** is a lightweight platform for managing prompt patterns as YAML files and exposing them via a simple REST API.  It makes it easy to define zero‑shot, few‑shot, chain‑of‑thought, self‑consistency and other prompting strategies in a machine‑readable format and serve them to chat bots, spreadsheets, and web applications.

## Features

* **Prompt as Code**: define prompts in `prompts/prompts.yaml` using a clear structure including model selection, strategy (zero‑shot, few‑shot, CoT, self‑consistency), system instructions and templates for user messages.
* **REST API**: run prompts via a simple HTTP endpoint (`POST /run/{prompt_id}`) with variables passed in the request body.
* **Extensible strategies**: built‑in support for chain‑of‑thought and self‑consistency.  Additional strategies such as ReAct can be added by extending the runtime.
* **Separation of logic and interface**: the core prompt engine lives in the `api/` module.  Clients such as chatbots or spreadsheet scripts can be built on top without changing the core.

## Running locally

Install dependencies and start the server:

```bash
pip install -r requirements.txt
uvicorn api.main:app --reload
```

Then call the API with your favourite HTTP client:

```bash
curl -X POST "http://localhost:8000/run/movie_sentiment" \
  -H "Content-Type: application/json" \
  -d '{"variables": {"review": "Her is a disturbing study of loneliness."}}'
```

### Docker

To build and run with Docker:

```bash
docker build -t super-prompt .
docker run -p 8000:8000 super-prompt
```

## Customising prompts

Prompts are defined in `prompts/prompts.yaml`.  Each entry has an ID and fields for the prompt type, strategy, model, configuration, system instructions, few‑shot examples, and a user template.  Variables in the template are rendered using Jinja2.

Add your own prompt definitions to this file, or store them in multiple YAML files and load them on startup by adjusting the `PROMPTS_PATH` environment variable.

## Testing

Simple tests live in `prompts/tests/`.  They ensure the YAML is valid and that required prompt IDs are present.  Use `pytest` to run the tests:

```bash
pytest
```

## Extending

To add new prompting strategies (e.g. ReAct), edit `api/runtime.py` and implement the logic in the `run` method.  You can also modify `LLMClient` in `api/llm_client.py` to integrate with your preferred language model provider.

## License

This project is provided under the MIT License.  See `LICENSE` for details.