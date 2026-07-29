from __future__ import annotations

from typing import Any


REFERENCE_CACHE_SECONDS = 300


REFERENCE_RESOURCES: dict[str, dict[str, Any]] = {
    "batting-styles": {
        "model_name": "BattingStyle",
        "label": "Batting styles",
        "description": "Available batting-hand and batting-style values.",
    },
    "bowling-styles": {
        "model_name": "BowlingStyle",
        "label": "Bowling styles",
        "description": "Available pace and spin bowling styles.",
    },
    "player-roles": {
        "model_name": "PlayerRole",
        "label": "Player roles",
        "description": "Primary cricket roles assigned to players.",
    },
    "player-statuses": {
        "model_name": "PlayerStatus",
        "label": "Player statuses",
        "description": "Availability and registration statuses for players.",
    },
    "player-types": {
        "model_name": "PlayerType",
        "label": "Player types",
        "description": "Registration categories for players.",
    },
    "match-formats": {
        "model_name": "MatchFormat",
        "label": "Match formats",
        "description": "Official and custom cricket match formats.",
    },
    "match-statuses": {
        "model_name": "MatchStatus",
        "label": "Match statuses",
        "description": "Lifecycle statuses used by cricket matches.",
    },
    "match-results": {
        "model_name": "MatchResult",
        "label": "Match results",
        "description": "Supported final match result types.",
    },
    "toss-decisions": {
        "model_name": "TossDecision",
        "label": "Toss decisions",
        "description": "Choices available to the toss winner.",
    },
    "dismissal-types": {
        "model_name": "DismissalType",
        "label": "Dismissal types",
        "description": "Supported cricket wicket and dismissal types.",
    },
    "extra-types": {
        "model_name": "ExtraType",
        "label": "Extra types",
        "description": "Supported scoring extras.",
    },
    "ground-types": {
        "model_name": "GroundType",
        "label": "Ground types",
        "description": "Available cricket ground categories.",
    },
    "pitch-types": {
        "model_name": "PitchType",
        "label": "Pitch types",
        "description": "Available cricket pitch and surface types.",
    },
    "tournament-types": {
        "model_name": "TournamentType",
        "label": "Tournament types",
        "description": "Supported tournament structures.",
    },
    "competition-types": {
        "model_name": "CompetitionType",
        "label": "Competition types",
        "description": "Supported competition categories.",
    },
    "tournament-statuses": {
        "model_name": "TournamentStatus",
        "label": "Tournament statuses",
        "description": "Lifecycle statuses used by tournaments.",
    },
}