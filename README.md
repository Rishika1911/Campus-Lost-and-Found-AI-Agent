# Campus Lost & Found Intelligent Agent

A software-based AI agent built with Python's standard library. It helps students recover belongings by matching lost-item reports against found-item reports.

## Run the project
1. Install Python 3.9 or later.
2. Open a terminal in this folder.
3. Run `python app.py`.
4. Open `http://127.0.0.1:8000` in a browser.

No third-party Python packages are required.

## Try the demo
Sample found reports are loaded automatically. Submit a lost report such as **Black wireless earbuds in charging case**, category **Electronics**, colour **Black**, location **Library, second floor**, date **2026-12-06**. The agent ranks the candidate reports and explains the signals used.

## Intelligent agent design
- **Percepts:** description, category, colour, location, date and optional details.
- **Knowledge / internal state:** reports stored in `data/reports.json`.
- **Reasoning:** weighted, explainable matching score.
- **Actions:** save reports, rank possible matches, explain match evidence and recommend a next step.
- **Environment:** campus lost-and-found reports submitted through the web interface.

## Scoring model
| Signal | Maximum weight |
|---|---:|
| Description keyword overlap (Jaccard similarity) | 42 |
| Same category | 22 |
| Same colour | 16 |
| Similar location | 12 |
| Date proximity | 8 |
| **Total** | **100** |

The score is a heuristic ranking, not a probability. Users should verify a distinctive feature and contact the campus desk before collecting an item.

## Project structure
- `app.py` — Python application and agent logic
- `data/reports.json` — local JSON report database (created automatically)
- `screenshots/` — application screenshots
- `PROJECT_REPORT.pdf` — assignment report
- `requirements.txt` — no external dependencies

## Limitations and future improvements
This prototype uses keyword and attribute similarity rather than a trained language model. Future versions can add semantic embeddings, authentication, image-based recognition, notifications, a central database and moderation.

## GitHub submission
Create a public repository in your GitHub account, upload this folder, and paste its URL into your assignment. Publishing requires signing in to your account.
