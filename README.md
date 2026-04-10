# PurpleMerit War Room — Multi-Agent Launch Decision System

A multi-agent system that simulates a cross-functional "war room" during a product launch. The system analyzes a mock dashboard (metrics + user feedback) and produces a structured launch decision: **Proceed / Pause / Roll Back**, along with a concise action plan.

## Architecture

```
Orchestrator
├── Phase 1: Independent Analysis
│   ├── Data Analyst Agent    → Metrics, anomalies, trends
│   ├── Product Manager Agent → Success criteria, go/no-go framing
│   └── Marketing/Comms Agent → Sentiment, brand risk, messaging
├── Phase 2: Risk Review
│   └── Risk/Critic Agent     → Challenges assumptions, risk register
└── Phase 3: Synthesis
    └── Final structured JSON decision
```

### Agents
| Agent | Responsibility | Tools Used |
|-------|---------------|------------|
| **Data Analyst** | Quantitative metrics, anomalies, trends | `aggregate_metrics`, `detect_anomalies`, `compare_trends` |
| **Product Manager** | Success criteria, user impact, go/no-go | `aggregate_metrics`, `analyze_sentiment` |
| **Marketing/Comms** | Perception, messaging, communication plan | `analyze_sentiment`, `extract_top_issues` |
| **Risk/Critic** | Challenge assumptions, risk register | `detect_anomalies` (stricter threshold) |

### Tools
- **`aggregate_metrics`** — summary stats (mean, min, max, % change)
- **`detect_anomalies`** — z-score based anomaly detection
- **`compare_trends`** — first-half vs second-half trend comparison
- **`analyze_sentiment`** — sentiment distribution + trend over time
- **`extract_top_issues`** — keyword-grouped issue extraction

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set API key (create .env file)
echo GEMINI_API_KEY=your_key_here > .env

# 3. Run the system
python main.py
```

## Output

- `output/final_decision.json` — structured launch decision
- `output/trace.log` — full traceability log of all agent steps and tool calls

## Mock Data

- `data/metrics.json` — 14-day time series (8 metrics)
- `data/user_feedback.json` — 40 user feedback entries
- `data/release_notes.md` — feature description + known issues

## Requirements

- Python 3.10+
- Google Gemini API key (loaded via `GEMINI_API_KEY` env var)
