# Sports Injury Triage and Recovery Support

Educational AI demo that inspects synthetic sports injury cases and returns structured recovery support as JSON.

## Project structure

```
my-ai-project-sports-recovery/
├── main.py                 # FastAPI backend
├── index.html              # Demo frontend (served at /ui/)
├── prompts/
│   ├── case_prompt.txt     # Active AI prompt (used by backend)
│   └── triage_prompt.txt   # Backup copy of prompt
├── cases/
│   └── sample_cases.json   # Demo input examples
├── src/
│   └── symptom_parser.py   # CLI helper to preview cases
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Set `DEEPSEEK_API_KEY` in `.env`. Never commit your real API key.

## Run

```bash
uvicorn main:app --reload
```

- **Web UI:** [http://127.0.0.1:8000/ui/](http://127.0.0.1:8000/ui/)
- **API info:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

## Output schema

The model returns JSON with these fields:

| Field | Purpose |
|-------|---------|
| `injury_area` | Body region affected |
| `symptom_summary` | Observed symptoms (not a diagnosis) |
| `urgency_level` | `low`, `moderate`, `high`, or `seek_care_now` |
| `red_flags` | Warning signs needing professional care |
| `recovery_guidance` | General recovery support |
| `recommended_next_steps` | Actionable next steps |
| `disclaimer` | Educational-only disclaimer |

## API

`POST /analyze`

```json
{
  "case_text": "Sharp pain on the outside of my right knee after a 10k..."
}
```

## Demo tip

Paste a case from `cases/sample_cases.json` into the UI during your presentation.

**Safety note:** Educational demo only. Do not enter real patient data.
