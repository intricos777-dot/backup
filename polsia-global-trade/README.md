<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Polsia Global Trade — AI Import/Export Business

Run from project directory. Do not operate from ~/.

## Quickstart

cd /home/livings/Projects/polsia-global-trade
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn backend.main:app --reload

Open http://127.0.0.1:8778
