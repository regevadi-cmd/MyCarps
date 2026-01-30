from __future__ import annotations

from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any


class RulesConfigModel(BaseModel):
    max_odds_multiple: float = 3.0
    odds_scheme: str = "3-4-5x"
    field_payout_2: int = 2
    field_payout_12: int = 2
    table_min: float = 5.0
    table_max: float = 1000.0


class GameNewRequest(BaseModel):
    bankroll: float = Field(..., gt=0)
    seed: Optional[int] = None
    rules_config: Optional[RulesConfigModel] = None


class BetRequest(BaseModel):
    bet_type: str
    amount: float = Field(..., gt=0)
    params: Dict[str, Any] = Field(default_factory=dict)


class SimulateRequest(BaseModel):
    strategy: Dict[str, Any] = Field(default_factory=dict)
    bankroll: float = Field(..., gt=0)
    rolls: int = Field(500, gt=0)
    seed: Optional[int] = None
    rules_config: Optional[RulesConfigModel] = None


class HeatmapRequest(BaseModel):
    bet_type: str
    metric: str = "house_edge"
    x_values: List[Any]
    y_values: List[Any]


class LearnRunRequest(BaseModel):
    lesson_id: str
    step_id: Optional[str] = None
    user_choice: Optional[str] = None
