# Craps Lab

A production-ready CRAPS (casino dice) simulator + teaching tool.

Features:
- Interactive table with correct come-out + point logic
- Pass, Don't Pass, Come, Don't Come, Odds, Field, Place, Hardways
- House edge analytics + EV/variance + heatmaps
- Guided lessons with quizzes and explanations
- Monte Carlo simulation presets (Pass + Odds, Don't Pass + Odds, Place 6/8, Iron Cross)

## Repo Structure
```
/backend   FastAPI backend + domain model + tests
/frontend  React + TypeScript + Vite UI
```

## Backend Setup
```
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Environment variables (optional):
- `CORS_ORIGINS` (comma-separated, default `http://localhost:5173`)

## Frontend Setup
```
cd frontend
npm install
npm run dev
```

Optional environment variables:
- `VITE_API_BASE` (default `http://localhost:8000`)

## API Overview
- `POST /api/game/new`
- `POST /api/game/{game_id}/bet`
- `POST /api/game/{game_id}/roll`
- `GET /api/game/{game_id}/state`
- `POST /api/simulate`
- `GET /api/odds/house-edge`
- `POST /api/odds/heatmap`
- `GET /api/learn/lessons`
- `POST /api/learn/run`

## Simulation Presets
Use `/api/simulate` with:
- `pass_odds`
- `dont_pass_odds`
- `place_6_8`
- `iron_cross`

## Rules and Payout Assumptions
- Pass Line wins 7/11 on come-out; loses 2/3/12; point set on 4/5/6/8/9/10
- Don't Pass wins 2/3; loses 7/11; pushes on 12
- Odds pay true odds (configurable max odds / 3-4-5x scheme)
- Field pays 1:1 on 3/4/9/10/11; 2 and 12 configurable
- Place: 4/10 pays 9:5, 5/9 pays 7:5, 6/8 pays 7:6
- Hardways: 4/10 pays 7:1, 6/8 pays 9:1; lose on easy or 7

## Deployment Notes
Backend:
- Render/Fly/Heroku can run `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Ensure `CORS_ORIGINS` includes your frontend URL

Frontend:
- Vercel/Netlify build command: `npm run build`
- Output directory: `dist`
- Set `VITE_API_BASE` to your backend URL

## Tests
```
cd backend
pytest
```

## Known Limitations / Roadmap
- Add betting UI for more bet variants and odds selection per bet
- Add exporting of simulation results to CSV directly in UI
- Add multi-user persistent game storage (database)
- Add extended lesson flows and dice-roll animations
