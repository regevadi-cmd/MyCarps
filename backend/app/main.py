from __future__ import annotations

import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .engine.analytics import (
    canonical_house_edge_table,
    heatmap_data,
    simulate,
)
from .engine.bets import BetType
from .engine.game import GameState
from .engine.rules import RulesConfig
from .learn import list_lessons, run_lesson
from .schemas import (
    BetRequest,
    GameNewRequest,
    HeatmapRequest,
    LearnRunRequest,
    SimulateRequest,
)
from .store import game_store


app = FastAPI(title="Craps Simulator API", version="1.0.0")

cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in cors_origins if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def rules_from_model(model) -> RulesConfig:
    if model is None:
        return RulesConfig()
    data = model.model_dump() if hasattr(model, "model_dump") else model.dict()
    return RulesConfig(**data)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/game/new")
def game_new(payload: GameNewRequest) -> dict:
    rules = rules_from_model(payload.rules_config)
    game = GameState(bankroll=payload.bankroll, rules=rules, seed=payload.seed)
    game_store.create(game)
    return game.to_state()


@app.get("/api/game/{game_id}/state")
def game_state(game_id: str) -> dict:
    try:
        game = game_store.get(game_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Game not found")
    return game.to_state()


@app.post("/api/game/{game_id}/bet")
def game_bet(game_id: str, payload: BetRequest) -> dict:
    try:
        game = game_store.get(game_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Game not found")
    try:
        bet_type = BetType(payload.bet_type)
        bet = game.place_bet(bet_type, payload.amount, payload.params)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"bet": game._bet_to_dict(bet), "state": game.to_state()}


@app.post("/api/game/{game_id}/roll")
def game_roll(game_id: str) -> dict:
    try:
        game = game_store.get(game_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Game not found")
    dice_roll, resolved, messages = game.roll()
    return {
        "dice": {
            "die1": dice_roll.die1,
            "die2": dice_roll.die2,
            "total": dice_roll.total,
            "is_hard": dice_roll.is_hard,
        },
        "resolved": [r.__dict__ for r in resolved],
        "messages": messages,
        "state": game.to_state(),
    }


@app.post("/api/simulate")
def simulate_api(payload: SimulateRequest) -> dict:
    rules = rules_from_model(payload.rules_config)
    result = simulate(payload.strategy, payload.bankroll, payload.rolls, payload.seed, rules)
    return {
        "bankroll_series": result.bankroll_series,
        "profit_series": result.profit_series,
        "total_wagered": result.total_wagered,
        "net_profit": result.net_profit,
        "roi": result.roi,
        "house_edge_estimate": result.house_edge_estimate,
        "house_edge_ci": result.house_edge_ci,
        "variance": result.variance,
        "stdev": result.stdev,
    }


@app.get("/api/odds/house-edge")
def house_edge() -> dict:
    rules = RulesConfig()
    table = canonical_house_edge_table(rules)
    return {"rows": table, "rules": rules.__dict__}


@app.post("/api/odds/heatmap")
def odds_heatmap(payload: HeatmapRequest) -> dict:
    rules = RulesConfig()
    data = heatmap_data(payload.bet_type, payload.metric, payload.x_values, payload.y_values, rules)
    return data


@app.get("/api/learn/lessons")
def learn_lessons() -> dict:
    return {"lessons": list_lessons()}


@app.post("/api/learn/run")
def learn_run(payload: LearnRunRequest) -> dict:
    try:
        return run_lesson(payload.lesson_id, payload.step_id, payload.user_choice)
    except KeyError:
        raise HTTPException(status_code=404, detail="Lesson not found")
