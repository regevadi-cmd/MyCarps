from __future__ import annotations

from typing import Dict, List, Optional


LESSONS: List[Dict] = [
    {
        "id": "come_out",
        "title": "Come-out Roll Basics",
        "summary": "Learn how Pass and Don't Pass behave on the come-out roll.",
        "steps": [
            {
                "id": "co_1",
                "text": "Place a Pass Line bet. What wins on the come-out?",
                "choices": ["7 or 11", "2 or 3", "Any point number"],
                "answer": "7 or 11",
                "explanation": "Pass Line wins immediately on 7 or 11 on the come-out roll.",
            },
            {
                "id": "co_2",
                "text": "What happens to a Don't Pass bet on 12 on the come-out?",
                "choices": ["Wins", "Loses", "Push"],
                "answer": "Push",
                "explanation": "Standard rules push on 12 for Don't Pass on the come-out.",
            },
        ],
    },
    {
        "id": "true_odds",
        "title": "True Odds and Odds Bets",
        "summary": "Why odds bets have 0% house edge.",
        "steps": [
            {
                "id": "to_1",
                "text": "Odds bets pay true odds. What does that mean?",
                "choices": ["Casino sets payout", "Payout matches probability", "Always 1:1"],
                "answer": "Payout matches probability",
                "explanation": "True odds means the payout ratio equals the probability ratio of winning vs losing.",
            },
            {
                "id": "to_2",
                "text": "What is the house edge on an odds bet?",
                "choices": ["0%", "1.41%", "5%"],
                "answer": "0%",
                "explanation": "Odds bets pay true odds, so they are fair in expectation.",
            },
        ],
    },
    {
        "id": "place_vs_field",
        "title": "Place vs Field",
        "summary": "Compare how place and field bets resolve.",
        "steps": [
            {
                "id": "pf_1",
                "text": "A Field bet wins on which totals?",
                "choices": ["2,3,4,9,10,11,12", "4,5,6,8,9,10", "7,11"],
                "answer": "2,3,4,9,10,11,12",
                "explanation": "Field wins on 2,3,4,9,10,11,12 and loses on 5,6,7,8.",
            },
            {
                "id": "pf_2",
                "text": "Place bets win on their number and lose on what?",
                "choices": ["7", "Any non-point", "2 or 12"],
                "answer": "7",
                "explanation": "Place bets stay up until they hit or a 7 rolls.",
            },
        ],
    },
]


def list_lessons() -> List[Dict]:
    return [{"id": l["id"], "title": l["title"], "summary": l["summary"]} for l in LESSONS]


def run_lesson(lesson_id: str, step_id: Optional[str], user_choice: Optional[str]) -> Dict:
    lesson = next((l for l in LESSONS if l["id"] == lesson_id), None)
    if not lesson:
        raise KeyError("Lesson not found")

    steps = lesson["steps"]
    if step_id is None:
        step = steps[0]
        return {"lesson_id": lesson_id, "step": step, "is_correct": None, "next_step_id": step["id"]}

    current_index = next((i for i, s in enumerate(steps) if s["id"] == step_id), None)
    if current_index is None:
        step = steps[0]
        return {"lesson_id": lesson_id, "step": step, "is_correct": None, "next_step_id": step["id"]}

    step = steps[current_index]
    is_correct = user_choice == step["answer"] if user_choice is not None else None
    next_step = steps[current_index + 1] if current_index + 1 < len(steps) else None

    return {
        "lesson_id": lesson_id,
        "step": step,
        "is_correct": is_correct,
        "next_step_id": next_step["id"] if next_step else None,
        "done": next_step is None,
    }
