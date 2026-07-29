from __future__ import annotations

from typing import Any

from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db


# ------------------------------------------------------------------
# Reference data
#
# Extra keys are allowed here. Before inserting, the seeder keeps only
# keys that are actual columns on the corresponding SQLAlchemy model.
#
# This lets the seeder support slightly different reference-model
# structures without failing.
# ------------------------------------------------------------------

REFERENCE_DATA: dict[str, list[dict[str, Any]]] = {
    # ==============================================================
    # Player reference data
    # ==============================================================

    "BattingStyle": [
        {
            "code": "RIGHT_HAND",
            "name": "Right-hand Batter",
            "short_name": "RHB",
            "description": "Bats primarily with a right-handed stance.",
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "LEFT_HAND",
            "name": "Left-hand Batter",
            "short_name": "LHB",
            "description": "Bats primarily with a left-handed stance.",
            "display_order": 2,
            "is_active": True,
        },
    ],

    "BowlingStyle": [
        {
            "code": "RIGHT_ARM_FAST",
            "name": "Right-arm Fast",
            "short_name": "RAF",
            "description": "Right-arm fast bowling.",
            "bowling_category": "PACE",
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "RIGHT_ARM_MEDIUM_FAST",
            "name": "Right-arm Medium Fast",
            "short_name": "RAMF",
            "description": "Right-arm medium-fast bowling.",
            "bowling_category": "PACE",
            "display_order": 2,
            "is_active": True,
        },
        {
            "code": "RIGHT_ARM_MEDIUM",
            "name": "Right-arm Medium",
            "short_name": "RAM",
            "description": "Right-arm medium pace bowling.",
            "bowling_category": "PACE",
            "display_order": 3,
            "is_active": True,
        },
        {
            "code": "LEFT_ARM_FAST",
            "name": "Left-arm Fast",
            "short_name": "LAF",
            "description": "Left-arm fast bowling.",
            "bowling_category": "PACE",
            "display_order": 4,
            "is_active": True,
        },
        {
            "code": "LEFT_ARM_MEDIUM_FAST",
            "name": "Left-arm Medium Fast",
            "short_name": "LAMF",
            "description": "Left-arm medium-fast bowling.",
            "bowling_category": "PACE",
            "display_order": 5,
            "is_active": True,
        },
        {
            "code": "LEFT_ARM_MEDIUM",
            "name": "Left-arm Medium",
            "short_name": "LAM",
            "description": "Left-arm medium pace bowling.",
            "bowling_category": "PACE",
            "display_order": 6,
            "is_active": True,
        },
        {
            "code": "RIGHT_ARM_OFF_BREAK",
            "name": "Right-arm Off Break",
            "short_name": "RAOB",
            "description": "Right-arm finger-spin bowling.",
            "bowling_category": "SPIN",
            "display_order": 7,
            "is_active": True,
        },
        {
            "code": "RIGHT_ARM_LEG_BREAK",
            "name": "Right-arm Leg Break",
            "short_name": "RALB",
            "description": "Right-arm wrist-spin bowling.",
            "bowling_category": "SPIN",
            "display_order": 8,
            "is_active": True,
        },
        {
            "code": "LEFT_ARM_ORTHODOX",
            "name": "Left-arm Orthodox",
            "short_name": "LAO",
            "description": "Left-arm orthodox finger-spin bowling.",
            "bowling_category": "SPIN",
            "display_order": 9,
            "is_active": True,
        },
        {
            "code": "LEFT_ARM_WRIST_SPIN",
            "name": "Left-arm Wrist Spin",
            "short_name": "LAWS",
            "description": "Left-arm wrist-spin bowling.",
            "bowling_category": "SPIN",
            "display_order": 10,
            "is_active": True,
        },
    ],

    "PlayerRole": [
        {
            "code": "BATTER",
            "name": "Batter",
            "description": "A player selected primarily for batting.",
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "BOWLER",
            "name": "Bowler",
            "description": "A player selected primarily for bowling.",
            "display_order": 2,
            "is_active": True,
        },
        {
            "code": "ALL_ROUNDER",
            "name": "All-rounder",
            "description": "A player who contributes with both bat and ball.",
            "display_order": 3,
            "is_active": True,
        },
        {
            "code": "WICKETKEEPER_BATTER",
            "name": "Wicketkeeper-batter",
            "description": "A wicketkeeper who also contributes as a batter.",
            "display_order": 4,
            "is_active": True,
        },
    ],

    "PlayerType": [
        {
            "code": "REGULAR",
            "name": "Regular Player",
            "description": "A regular registered member of the team.",
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "GUEST",
            "name": "Guest Player",
            "description": "A temporary or guest player.",
            "display_order": 2,
            "is_active": True,
        },
        {
            "code": "PROFESSIONAL",
            "name": "Professional Player",
            "description": "A professional or contracted player.",
            "display_order": 3,
            "is_active": True,
        },
        {
            "code": "YOUTH",
            "name": "Youth Player",
            "description": "A youth or junior-level player.",
            "display_order": 4,
            "is_active": True,
        },
    ],

    "PlayerStatus": [
        {
            "code": "ACTIVE",
            "name": "Active",
            "description": "Available for selection.",
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "INACTIVE",
            "name": "Inactive",
            "description": "Temporarily inactive.",
            "display_order": 2,
            "is_active": True,
        },
        {
            "code": "INJURED",
            "name": "Injured",
            "description": "Unavailable because of injury.",
            "display_order": 3,
            "is_active": True,
        },
        {
            "code": "UNAVAILABLE",
            "name": "Unavailable",
            "description": "Unavailable for current selection.",
            "display_order": 4,
            "is_active": True,
        },
        {
            "code": "SUSPENDED",
            "name": "Suspended",
            "description": "Suspended from selection.",
            "display_order": 5,
            "is_active": True,
        },
        {
            "code": "RETIRED",
            "name": "Retired",
            "description": "Retired from cricket.",
            "display_order": 6,
            "is_active": True,
        },
    ],

    # ==============================================================
    # Match reference data
    # ==============================================================

    "MatchFormat": [
        {
            "code": "T10",
            "name": "T10",
            "short_name": "T10",
            "description": "Ten overs per team.",
            "format_type": "LIMITED_OVERS",
            "format_category": "LIMITED_OVERS",
            "overs_per_innings": 10,
            "default_overs": 10,
            "max_overs": 10,
            "innings_per_team": 1,
            "balls_per_over": 6,
            "minimum_players": 3,
            "min_players_per_team": 3,
            "maximum_players": 11,
            "max_players_per_team": 11,
            "is_custom": False,
            "is_official": True,
            "supports_draw": False,
            "allows_draw": False,
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "T20",
            "name": "Twenty20",
            "short_name": "T20",
            "description": "Twenty overs per team.",
            "format_type": "LIMITED_OVERS",
            "format_category": "LIMITED_OVERS",
            "overs_per_innings": 20,
            "default_overs": 20,
            "max_overs": 20,
            "innings_per_team": 1,
            "balls_per_over": 6,
            "minimum_players": 3,
            "min_players_per_team": 3,
            "maximum_players": 11,
            "max_players_per_team": 11,
            "is_custom": False,
            "is_official": True,
            "supports_draw": False,
            "allows_draw": False,
            "display_order": 2,
            "is_active": True,
        },
        {
            "code": "ODI",
            "name": "One Day",
            "short_name": "ODI",
            "description": "Fifty overs per team.",
            "format_type": "LIMITED_OVERS",
            "format_category": "LIMITED_OVERS",
            "overs_per_innings": 50,
            "default_overs": 50,
            "max_overs": 50,
            "innings_per_team": 1,
            "balls_per_over": 6,
            "minimum_players": 3,
            "min_players_per_team": 3,
            "maximum_players": 11,
            "max_players_per_team": 11,
            "is_custom": False,
            "is_official": True,
            "supports_draw": False,
            "allows_draw": False,
            "display_order": 3,
            "is_active": True,
        },
        {
            "code": "TEST",
            "name": "Test Match",
            "short_name": "TEST",
            "description": "Multi-innings long-form cricket.",
            "format_type": "MULTI_INNINGS",
            "format_category": "MULTI_INNINGS",
            "overs_per_innings": None,
            "default_overs": None,
            "max_overs": None,
            "innings_per_team": 2,
            "balls_per_over": 6,
            "minimum_players": 3,
            "min_players_per_team": 3,
            "maximum_players": 11,
            "max_players_per_team": 11,
            "is_custom": False,
            "is_official": True,
            "supports_draw": True,
            "allows_draw": True,
            "display_order": 4,
            "is_active": True,
        },
        {
            "code": "CUSTOM",
            "name": "Custom Match",
            "short_name": "CUSTOM",
            "description": "User-configurable overs and team size.",
            "format_type": "CUSTOM",
            "format_category": "CUSTOM",
            "overs_per_innings": None,
            "default_overs": None,
            "max_overs": None,
            "innings_per_team": 1,
            "balls_per_over": 6,
            "minimum_players": 3,
            "min_players_per_team": 3,
            "maximum_players": 11,
            "max_players_per_team": 11,
            "is_custom": True,
            "is_official": False,
            "supports_draw": False,
            "allows_draw": False,
            "display_order": 5,
            "is_active": True,
        },
    ],

    "MatchStatus": [
        {
            "code": "DRAFT",
            "name": "Draft",
            "description": "Match setup is not complete.",
            "is_terminal": False,
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "SCHEDULED",
            "name": "Scheduled",
            "description": "Match is scheduled.",
            "is_terminal": False,
            "display_order": 2,
            "is_active": True,
        },
        {
            "code": "TOSS_COMPLETED",
            "name": "Toss Completed",
            "description": "Toss result has been recorded.",
            "is_terminal": False,
            "display_order": 3,
            "is_active": True,
        },
        {
            "code": "IN_PROGRESS",
            "name": "In Progress",
            "description": "Match is currently being played.",
            "is_terminal": False,
            "display_order": 4,
            "is_active": True,
        },
        {
            "code": "INNINGS_BREAK",
            "name": "Innings Break",
            "description": "Match is between innings.",
            "is_terminal": False,
            "display_order": 5,
            "is_active": True,
        },
        {
            "code": "COMPLETED",
            "name": "Completed",
            "description": "Match has been completed.",
            "is_terminal": True,
            "display_order": 6,
            "is_active": True,
        },
        {
            "code": "ABANDONED",
            "name": "Abandoned",
            "description": "Match was abandoned.",
            "is_terminal": True,
            "display_order": 7,
            "is_active": True,
        },
        {
            "code": "CANCELLED",
            "name": "Cancelled",
            "description": "Match was cancelled.",
            "is_terminal": True,
            "display_order": 8,
            "is_active": True,
        },
    ],

    "MatchResult": [
        {
            "code": "WIN",
            "name": "Win",
            "description": "One team won the match.",
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "TIE",
            "name": "Tie",
            "description": "Both teams finished with equal scores.",
            "display_order": 2,
            "is_active": True,
        },
        {
            "code": "DRAW",
            "name": "Draw",
            "description": "The match ended in a draw.",
            "display_order": 3,
            "is_active": True,
        },
        {
            "code": "NO_RESULT",
            "name": "No Result",
            "description": "No official result was possible.",
            "display_order": 4,
            "is_active": True,
        },
        {
            "code": "ABANDONED",
            "name": "Abandoned",
            "description": "The match was abandoned.",
            "display_order": 5,
            "is_active": True,
        },
    ],

    "TossDecision": [
        {
            "code": "BAT",
            "name": "Bat",
            "description": "The toss winner chooses to bat first.",
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "BOWL",
            "name": "Bowl",
            "description": "The toss winner chooses to bowl first.",
            "display_order": 2,
            "is_active": True,
        },
    ],

    # ==============================================================
    # Scoring reference data
    # ==============================================================

    "ExtraType": [
        {
            "code": "WIDE",
            "name": "Wide",
            "short_name": "Wd",
            "description": "A delivery called wide.",
            "is_legal_delivery": False,
            "counts_against_bowler": True,
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "NO_BALL",
            "name": "No Ball",
            "short_name": "Nb",
            "description": "An illegal no-ball delivery.",
            "is_legal_delivery": False,
            "counts_against_bowler": True,
            "display_order": 2,
            "is_active": True,
        },
        {
            "code": "BYE",
            "name": "Bye",
            "short_name": "B",
            "description": "Runs completed without bat contact.",
            "is_legal_delivery": True,
            "counts_against_bowler": False,
            "display_order": 3,
            "is_active": True,
        },
        {
            "code": "LEG_BYE",
            "name": "Leg Bye",
            "short_name": "Lb",
            "description": "Runs completed after contact with the batter.",
            "is_legal_delivery": True,
            "counts_against_bowler": False,
            "display_order": 4,
            "is_active": True,
        },
        {
            "code": "PENALTY",
            "name": "Penalty Runs",
            "short_name": "P",
            "description": "Penalty runs awarded by the officials.",
            "is_legal_delivery": True,
            "counts_against_bowler": False,
            "display_order": 5,
            "is_active": True,
        },
    ],

    "DismissalType": [
        {
            "code": "BOWLED",
            "name": "Bowled",
            "description": "The delivery hits and breaks the wicket.",
            "is_bowler_wicket": True,
            "counts_as_batter_out": True,
            "requires_fielder": False,
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "CAUGHT",
            "name": "Caught",
            "description": "The ball is caught before touching the ground.",
            "is_bowler_wicket": True,
            "counts_as_batter_out": True,
            "requires_fielder": True,
            "display_order": 2,
            "is_active": True,
        },
        {
            "code": "LBW",
            "name": "LBW",
            "description": "The batter is out leg before wicket.",
            "is_bowler_wicket": True,
            "counts_as_batter_out": True,
            "requires_fielder": False,
            "display_order": 3,
            "is_active": True,
        },
        {
            "code": "RUN_OUT",
            "name": "Run Out",
            "description": "The wicket is broken while the batter is out of ground.",
            "is_bowler_wicket": False,
            "counts_as_batter_out": True,
            "requires_fielder": True,
            "display_order": 4,
            "is_active": True,
        },
        {
            "code": "STUMPED",
            "name": "Stumped",
            "description": "The wicketkeeper breaks the wicket while the batter is out.",
            "is_bowler_wicket": True,
            "counts_as_batter_out": True,
            "requires_fielder": True,
            "display_order": 5,
            "is_active": True,
        },
        {
            "code": "HIT_WICKET",
            "name": "Hit Wicket",
            "description": "The batter breaks their own wicket.",
            "is_bowler_wicket": True,
            "counts_as_batter_out": True,
            "requires_fielder": False,
            "display_order": 6,
            "is_active": True,
        },
        {
            "code": "RETIRED_OUT",
            "name": "Retired Out",
            "description": "The batter retires and is recorded out.",
            "is_bowler_wicket": False,
            "counts_as_batter_out": True,
            "requires_fielder": False,
            "display_order": 7,
            "is_active": True,
        },
        {
            "code": "RETIRED_HURT",
            "name": "Retired Hurt",
            "description": "The batter retires because of injury and is not out.",
            "is_bowler_wicket": False,
            "counts_as_batter_out": False,
            "requires_fielder": False,
            "display_order": 8,
            "is_active": True,
        },
        {
            "code": "OBSTRUCTING_FIELD",
            "name": "Obstructing the Field",
            "description": "The batter deliberately obstructs the fielding side.",
            "is_bowler_wicket": False,
            "counts_as_batter_out": True,
            "requires_fielder": False,
            "display_order": 9,
            "is_active": True,
        },
        {
            "code": "TIMED_OUT",
            "name": "Timed Out",
            "description": "The incoming batter is not ready within the allowed time.",
            "is_bowler_wicket": False,
            "counts_as_batter_out": True,
            "requires_fielder": False,
            "display_order": 10,
            "is_active": True,
        },
        {
            "code": "HIT_BALL_TWICE",
            "name": "Hit the Ball Twice",
            "description": "The batter illegally hits the ball twice.",
            "is_bowler_wicket": False,
            "counts_as_batter_out": True,
            "requires_fielder": False,
            "display_order": 11,
            "is_active": True,
        },
    ],

    # ==============================================================
    # Ground and pitch data
    # ==============================================================

    "GroundType": [
        {
            "code": "OUTDOOR",
            "name": "Outdoor Ground",
            "description": "A standard outdoor cricket ground.",
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "INDOOR",
            "name": "Indoor Ground",
            "description": "An indoor cricket facility.",
            "display_order": 2,
            "is_active": True,
        },
        {
            "code": "PRACTICE",
            "name": "Practice Ground",
            "description": "A practice or training facility.",
            "display_order": 3,
            "is_active": True,
        },
    ],

    "PitchType": [
        {
            "code": "GREEN",
            "name": "Green Pitch",
            "description": "A pitch with visible grass that may assist pace bowling.",
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "HARD",
            "name": "Hard Pitch",
            "description": "A hard surface that usually offers consistent bounce.",
            "display_order": 2,
            "is_active": True,
        },
        {
            "code": "FLAT",
            "name": "Flat Pitch",
            "description": "A batting-friendly pitch with limited assistance.",
            "display_order": 3,
            "is_active": True,
        },
        {
            "code": "DRY",
            "name": "Dry Pitch",
            "description": "A dry pitch that may deteriorate and assist spin.",
            "display_order": 4,
            "is_active": True,
        },
        {
            "code": "DUSTY",
            "name": "Dusty Pitch",
            "description": "A dusty surface likely to assist spin bowling.",
            "display_order": 5,
            "is_active": True,
        },
        {
            "code": "DAMP",
            "name": "Damp Pitch",
            "description": "A moisture-affected pitch.",
            "display_order": 6,
            "is_active": True,
        },
        {
            "code": "MAT",
            "name": "Matting Pitch",
            "description": "An artificial matting wicket.",
            "display_order": 7,
            "is_active": True,
        },
        {
            "code": "CONCRETE",
            "name": "Concrete Pitch",
            "description": "A hard concrete playing surface.",
            "display_order": 8,
            "is_active": True,
        },
    ],

    # ==============================================================
    # Tournament data
    # ==============================================================

    "TournamentType": [
        {
            "code": "LEAGUE",
            "name": "League",
            "description": "Teams play league fixtures before final standings.",
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "KNOCKOUT",
            "name": "Knockout",
            "description": "Losing teams are eliminated.",
            "display_order": 2,
            "is_active": True,
        },
        {
            "code": "ROUND_ROBIN",
            "name": "Round Robin",
            "description": "Every team plays every other team.",
            "display_order": 3,
            "is_active": True,
        },
        {
            "code": "GROUP_AND_KNOCKOUT",
            "name": "Group and Knockout",
            "description": "Group stage followed by knockout rounds.",
            "display_order": 4,
            "is_active": True,
        },
        {
            "code": "SERIES",
            "name": "Series",
            "description": "A sequence of matches between selected teams.",
            "display_order": 5,
            "is_active": True,
        },
    ],

    "CompetitionType": [
        {
            "code": "TOURNAMENT",
            "name": "Tournament",
            "description": "A multi-team tournament competition.",
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "LEAGUE",
            "name": "League",
            "description": "A league-based competition.",
            "display_order": 2,
            "is_active": True,
        },
        {
            "code": "SERIES",
            "name": "Series",
            "description": "A series of matches.",
            "display_order": 3,
            "is_active": True,
        },
        {
            "code": "FRIENDLY",
            "name": "Friendly",
            "description": "A non-competitive friendly event.",
            "display_order": 4,
            "is_active": True,
        },
    ],

    "TournamentStatus": [
        {
            "code": "DRAFT",
            "name": "Draft",
            "description": "Tournament setup is incomplete.",
            "is_terminal": False,
            "display_order": 1,
            "is_active": True,
        },
        {
            "code": "REGISTRATION_OPEN",
            "name": "Registration Open",
            "description": "Team registration is currently open.",
            "is_terminal": False,
            "display_order": 2,
            "is_active": True,
        },
        {
            "code": "REGISTRATION_CLOSED",
            "name": "Registration Closed",
            "description": "Team registration has closed.",
            "is_terminal": False,
            "display_order": 3,
            "is_active": True,
        },
        {
            "code": "SCHEDULED",
            "name": "Scheduled",
            "description": "Tournament fixtures have been scheduled.",
            "is_terminal": False,
            "display_order": 4,
            "is_active": True,
        },
        {
            "code": "IN_PROGRESS",
            "name": "In Progress",
            "description": "Tournament matches are currently being played.",
            "is_terminal": False,
            "display_order": 5,
            "is_active": True,
        },
        {
            "code": "COMPLETED",
            "name": "Completed",
            "description": "Tournament has been completed.",
            "is_terminal": True,
            "display_order": 6,
            "is_active": True,
        },
        {
            "code": "CANCELLED",
            "name": "Cancelled",
            "description": "Tournament was cancelled.",
            "is_terminal": True,
            "display_order": 7,
            "is_active": True,
        },
    ],
}


IDENTITY_FIELD_PRIORITY = (
    "code",
    "slug",
    "key",
    "short_name",
    "name",
)


def _registered_models() -> dict[str, type]:
    """
    Return all mapped SQLAlchemy models indexed by their class names.
    """

    return {
        mapper.class_.__name__: mapper.class_
        for mapper in db.Model.registry.mappers
    }


def _model_column_names(model_class: type) -> set[str]:
    """
    Return all real database column names for one model.
    """

    return {
        column.name
        for column in model_class.__table__.columns
    }


def _clean_payload(
    model_class: type,
    raw_payload: dict[str, Any],
) -> dict[str, Any]:
    """
    Keep only keys that exist as columns on the target model.
    """

    column_names = _model_column_names(model_class)

    protected_columns = {
        "id",
        "created_at",
        "updated_at",
        "deleted_at",
    }

    return {
        key: value
        for key, value in raw_payload.items()
        if key in column_names
        and key not in protected_columns
    }


def _get_identity_field(
    model_class: type,
    payload: dict[str, Any],
) -> str:
    """
    Select the best available field for finding an existing row.
    """

    column_names = _model_column_names(model_class)

    for field_name in IDENTITY_FIELD_PRIORITY:
        if (
            field_name in column_names
            and field_name in payload
            and payload[field_name] not in (None, "")
        ):
            return field_name

    raise ValueError(
        f"Could not determine an identity field for "
        f"{model_class.__name__}. Expected one of: "
        f"{', '.join(IDENTITY_FIELD_PRIORITY)}"
    )


def _values_are_equal(
    current_value: Any,
    new_value: Any,
) -> bool:
    """
    Compare values used by the seeder.

    The string fallback handles values returned as enum-like or numeric
    database types.
    """

    if current_value == new_value:
        return True

    if current_value is None or new_value is None:
        return False

    return str(current_value) == str(new_value)


def seed_reference_data(
    *,
    strict: bool = False,
) -> dict[str, Any]:
    """
    Insert or update all supported reference data.

    Args:
        strict:
            When True, missing models cause an error.
            When False, missing models are reported and skipped.

    Returns:
        A dictionary containing created, updated, unchanged, and skipped
        counts.
    """

    models = _registered_models()

    summary: dict[str, Any] = {
        "created": 0,
        "updated": 0,
        "unchanged": 0,
        "skipped_models": [],
        "models": {},
    }

    try:
        for model_name, rows in REFERENCE_DATA.items():
            model_class = models.get(model_name)

            model_summary = {
                "created": 0,
                "updated": 0,
                "unchanged": 0,
            }

            if model_class is None:
                message = (
                    f"Reference model '{model_name}' "
                    f"is not registered."
                )

                if strict:
                    raise LookupError(message)

                summary["skipped_models"].append(model_name)
                continue

            for raw_row in rows:
                payload = _clean_payload(
                    model_class,
                    raw_row,
                )

                if not payload:
                    raise ValueError(
                        f"No compatible columns were found while "
                        f"seeding {model_name}."
                    )

                identity_field = _get_identity_field(
                    model_class,
                    payload,
                )

                identity_value = payload[identity_field]

                existing = (
                    db.session.query(model_class)
                    .filter(
                        getattr(
                            model_class,
                            identity_field,
                        )
                        == identity_value
                    )
                    .one_or_none()
                )

                if existing is None:
                    record = model_class(**payload)
                    db.session.add(record)

                    model_summary["created"] += 1
                    summary["created"] += 1
                    continue

                changed = False

                for field_name, new_value in payload.items():
                    if field_name == identity_field:
                        continue

                    current_value = getattr(
                        existing,
                        field_name,
                    )

                    if _values_are_equal(
                        current_value,
                        new_value,
                    ):
                        continue

                    setattr(
                        existing,
                        field_name,
                        new_value,
                    )

                    changed = True

                if changed:
                    model_summary["updated"] += 1
                    summary["updated"] += 1
                else:
                    model_summary["unchanged"] += 1
                    summary["unchanged"] += 1

            summary["models"][model_name] = model_summary

        db.session.commit()

    except (SQLAlchemyError, ValueError, LookupError):
        db.session.rollback()
        raise

    return summary


def format_reference_seed_summary(
    summary: dict[str, Any],
) -> str:
    """
    Format a human-readable seeding summary.
    """

    lines = [
        "=" * 72,
        "CRICPRO REFERENCE DATA SEED SUMMARY",
        "=" * 72,
    ]

    for model_name, values in summary["models"].items():
        lines.append(
            f"{model_name:<30} "
            f"created={values['created']:<3} "
            f"updated={values['updated']:<3} "
            f"unchanged={values['unchanged']:<3}"
        )

    if summary["skipped_models"]:
        lines.append("")
        lines.append(
            "Skipped models: "
            + ", ".join(summary["skipped_models"])
        )

    lines.extend(
        [
            "",
            f"Total created   : {summary['created']}",
            f"Total updated   : {summary['updated']}",
            f"Total unchanged : {summary['unchanged']}",
            "=" * 72,
        ]
    )

    return "\n".join(lines)