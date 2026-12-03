# novaRAG — Autonomous AI-Powered API Security Scanner

novaRAG is an AI-assisted API security testing platform that discovers REST API endpoints from an OpenAPI specification, creates a prioritized attack strategy, generates endpoint-aware test payloads, executes HTTP requests, evaluates responses with Google Gemini, and produces a structured security report.

It uses a modular, custom-built agent pipeline rather than a high-level agent orchestration framework.

## Features

- **OpenAPI discovery:** Reads the target's `/openapi.json` document and extracts endpoint paths, HTTP methods, summaries, and request fields.
- **AI-generated attack strategy:** Prioritizes endpoints according to their business context, such as financial and authentication operations.
- **Context-aware payload generation:** Uses Gemini to create endpoint-specific test payloads.
- **HTTP execution:** Sends generated requests to the configured target and records response details.
- **AI-assisted vulnerability analysis:** Evaluates request/response behavior and returns finding status, OWASP category, severity, confidence, impact, and remediation guidance.
- **Adaptive attack history:** Supplies previous attack context to later rounds to help avoid repeating payloads.
- **Fallback behavior:** Uses heuristic or template-based behavior when Gemini requests fail.
- **JSON reporting:** Stores strategy, attack history, execution logs, and the final security report.
- **Web interface:** Includes a Vue 3 + Vite frontend for dashboard and scan-related views.

## Try novaRAG Online

Try the live website here:

**[Launch novaRAG](https://nova-scan-ai-frontend.lovable.app/)**

## How It Works

```text
Target REST API
      |
      v
OpenAPI Discovery
      |
      v
Attack Strategy Agent
      |
      v
Hacker Agent <----- Attack History
      |
      v
HTTP Executor
      |
      v
Target API Response
      |
      v
Critic Agent (Gemini)
      |
      v
Attack History + Report Generator
      |
      v
JSON Security Report
```

The backend coordinates the scan. The agents communicate through structured Python data, while JSON files persist scan outputs.

## Technology Stack

| Layer | Technologies |
|---|---|
| AI model | Google Gemini (`gemini-flash-lite-latest`) |
| Backend API | Python, FastAPI, Uvicorn |
| Agent pipeline | Custom Python modules |
| HTTP requests | Requests |
| Frontend | Vue 3, Vite, JavaScript |
| UI libraries | PrimeVue, PrimeIcons, Tailwind CSS |
| Charts | Chart.js, vue-chartjs |
| Data storage | JSON files |
| API description | OpenAPI |

## Repository Structure

```text
novaRAG/
├── agents/
│   ├── attack_history.py
│   ├── attack_strategy_agent.py
│   ├── critic_agent.py
│   └── hacker_agent.py
├── discovery/
│   └── parser.py
├── executor/
│   └── executor.py
├── reporting/
│   ├── __init__.py
│   └── report_generator.py
├── target_app/
│   ├── __init__.py
│   ├── app.py
│   └── database.py
├── reports/                  # Generated strategy, history and report files
├── logs/                     # Generated execution logs
├── novaRag-frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
├── api.py                    # FastAPI dashboard/backend endpoints
├── main.py                   # Scan orchestrator
├── requirements.txt
└── README.md
```

## Prerequisites

Install the following before running the project:

- Python 3.11 or later
- Node.js and npm
- Git
- A Google Gemini API key

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/anmoln-27/novaRAG.git
cd novaRAG
```

If your GitHub repository uses a different URL, replace the clone URL above with that repository's URL.

### 2. Create and activate a Python virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install backend dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_api_key
TARGET_URL=http://127.0.0.1:8080
```

- `GOOGLE_API_KEY` is used by the Gemini-powered agents.
- `TARGET_URL` is the base URL of the API being tested. It must expose an OpenAPI document at `/openapi.json`.

Keep `.env` private. Do not commit API keys or other secrets to GitHub.

### 5. Install frontend dependencies

```bash
cd novaRag-frontend
npm install
cd ..
```

## Running novaRAG Locally

Run each component in a separate terminal from the repository root.

### Terminal 1 — Start the intentionally vulnerable target API

```bash
uvicorn app:app --app-dir target_app --reload --host 127.0.0.1 --port 8080
```

The target API will be available at:

- API: `http://127.0.0.1:8080`
- OpenAPI specification: `http://127.0.0.1:8080/openapi.json`
- Interactive API docs: `http://127.0.0.1:8080/docs`

### Terminal 2 — Start the novaRAG backend

```bash
uvicorn api:app --reload --host 127.0.0.1 --port 8000
```

Backend endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend health/message |
| POST | `/api/run` | Start a scan |
| GET | `/api/strategy` | Retrieve the generated attack strategy |
| GET | `/api/history` | Retrieve attack history |
| GET | `/api/report` | Retrieve the generated security report |

The interactive backend API documentation is available at `http://127.0.0.1:8000/docs`.

### Terminal 3 — Start the frontend

```bash
cd novaRag-frontend
npm run dev
```

Open the local URL printed by Vite in your browser (typically `http://localhost:5173`).

Start the target API before running a scan. Then use the frontend's scan controls or send a `POST` request to `http://127.0.0.1:8000/api/run`.

## Generated Output

The scan creates structured JSON output:

| File | Purpose |
|---|---|
| `reports/strategy.json` | AI-generated endpoint attack strategy |
| `reports/history.json` | Attack rounds, responses, and analysis |
| `reports/security_report.json` | Aggregated security assessment |
| `logs/attack_log.json` | HTTP execution records |

These files are generated at runtime and may not exist until the first scan completes.

## Vulnerability Testing Scope

The included demonstration target is a deliberately vulnerable FastAPI banking-style API with these routes:

| Endpoint | Purpose |
|---|---|
| `GET /` | Public information endpoint |
| `POST /login` | Login endpoint |
| `POST /transfer` | Transfer endpoint |

The target's transfer implementation intentionally omits important controls, including authentication, authorization, balance checks, and negative-amount validation. This makes it useful for demonstrating business-logic security testing in a local lab.

The scanner is designed to investigate areas such as:

- Authentication and access-control weaknesses
- Broken Object Level Authorization (BOLA)
- Business-logic abuse
- Negative or boundary-value transaction inputs
- Information disclosure
- API security misconfiguration

Detection results are AI-assisted and should be independently validated by a qualified security tester.

## Limitations

- The current discovery workflow is designed for REST APIs described by OpenAPI.
- Authentication flows such as JWT, OAuth 2.0, cookie sessions, and MFA are not fully implemented.
- Cross-endpoint exploit chaining is not implemented.
- The project currently uses local JSON files rather than a database.
- Gemini output is probabilistic. Findings and remediation suggestions can be incorrect or incomplete.
- The included target is a test application, not a production banking system.

## Responsible Use

- Scan only systems for which you have explicit authorization.
- Prefer local or dedicated staging environments.
- Never place production credentials, personal information, or real financial data in test payloads.
- Store generated reports securely; they may contain sensitive endpoint and response information.
- Review and verify all AI-generated findings before acting on them.
- Keep API keys in environment variables and out of source control.

## Future Improvements

Potential extensions include support for additional API protocols, authenticated testing flows, cross-endpoint testing, CI/CD integration, containerized deployment, and standardized benchmarking against intentionally vulnerable API test suites.

## License

No license file was present in the supplied repository. Add a `LICENSE` file before describing the project as open source or specifying reuse permissions.
