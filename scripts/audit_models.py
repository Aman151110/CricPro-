from __future__ import annotations

import sys
import warnings
from collections import defaultdict
from pathlib import Path
from typing import Any

from sqlalchemy.exc import (
    NoReferencedColumnError,
    NoReferencedTableError,
    SAWarning,
)
from sqlalchemy.orm import RelationshipProperty, configure_mappers


# ------------------------------------------------------------------
# Make project root importable when this script is run directly.
# ------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from app.extensions import db  # noqa: E402
import app.models  # noqa: E402, F401


class AuditReport:
    """Collects and prints model-audit results."""

    def __init__(self) -> None:
        self.passed: list[str] = []
        self.warnings: list[str] = []
        self.errors: list[str] = []

    def pass_check(self, message: str) -> None:
        self.passed.append(message)
        print(f"[PASS] {message}")

    def warn(self, message: str) -> None:
        self.warnings.append(message)
        print(f"[WARN] {message}")

    def fail(self, message: str) -> None:
        self.errors.append(message)
        print(f"[FAIL] {message}")

    def print_summary(self) -> None:
        print("\n" + "=" * 78)
        print("CRICPRO MODEL AUDIT SUMMARY")
        print("=" * 78)

        print(f"Passed checks : {len(self.passed)}")
        print(f"Warnings      : {len(self.warnings)}")
        print(f"Errors        : {len(self.errors)}")

        if self.warnings:
            print("\nWarnings:")

            for warning in self.warnings:
                print(f"  - {warning}")

        if self.errors:
            print("\nErrors:")

            for error in self.errors:
                print(f"  - {error}")

        print("=" * 78)

        if self.errors:
            print("RESULT: MODEL AUDIT FAILED")
        else:
            print("RESULT: MODEL AUDIT PASSED")


def get_mappers() -> list[Any]:
    """Return every mapper registered through Flask-SQLAlchemy."""

    return sorted(
        db.Model.registry.mappers,
        key=lambda mapper: (
            mapper.class_.__module__,
            mapper.class_.__name__,
        ),
    )


def check_mapper_configuration(report: AuditReport) -> bool:
    """Ensure every SQLAlchemy mapper can be configured."""

    try:
        configure_mappers()
    except Exception as exc:
        report.fail(
            "SQLAlchemy mapper configuration failed: "
            f"{exc.__class__.__name__}: {exc}"
        )
        return False

    report.pass_check("SQLAlchemy mapper configuration completed")
    return True


def check_mapper_count(report: AuditReport) -> None:
    """Ensure models were actually imported and registered."""

    mappers = get_mappers()
    mapper_count = len(mappers)

    if mapper_count == 0:
        report.fail("No SQLAlchemy model mappers were registered")
        return

    report.pass_check(f"{mapper_count} model mappers are registered")


def check_required_tables(report: AuditReport) -> None:
    """
    Confirm that the main CricPro tables are registered.

    Add new essential tables to this set as the project grows.
    """

    required_tables = {
        # Core
        "users",
        "players",
        "teams",
        "grounds",
        "matches",

        # Tournament management
        "tournament_editions",

        # Scoring
        "innings",
        "overs",
        "ball_events",
        "batting_innings",
        "bowling_innings",
        "fielding_innings",
        "partnerships",
        "fall_of_wickets",

        # Audit
        "activity_logs",

        # Analytics
        "career_stats",
        "player_batting_statistics",
        "player_bowling_statistics",
        "player_fielding_statistics",
        "edition_batting_statistics",
        "edition_bowling_statistics",
        "edition_fielding_statistics",
        "edition_team_statistics",
        "team_statistics",
        "ground_statistics",
    }

    registered_tables = set(db.metadata.tables.keys())
    missing_tables = sorted(required_tables - registered_tables)

    if missing_tables:
        for table_name in missing_tables:
            report.fail(f"Required table is not registered: {table_name}")

        return

    report.pass_check(
        f"All {len(required_tables)} required CricPro tables are registered"
    )


def check_duplicate_table_mappers(report: AuditReport) -> None:
    """
    Detect multiple mapped classes using the same table.

    This often happens when an old model class remains imported after a
    rename or when the same model is declared twice.
    """

    table_mappers: dict[str, list[Any]] = defaultdict(list)

    for mapper in get_mappers():
        table = mapper.local_table

        if table is None:
            continue

        table_mappers[table.fullname].append(mapper)

    duplicates = {
        table_name: mappers
        for table_name, mappers in table_mappers.items()
        if len(mappers) > 1
    }

    if not duplicates:
        report.pass_check("No table is mapped by multiple model classes")
        return

    for table_name, mappers in sorted(duplicates.items()):
        model_names = [
            f"{mapper.class_.__module__}.{mapper.class_.__name__}"
            for mapper in mappers
        ]

        report.fail(
            f"Table '{table_name}' has multiple mapped classes: "
            f"{', '.join(model_names)}"
        )


def check_duplicate_model_names(report: AuditReport) -> None:
    """
    Detect duplicate mapped class names in different modules.

    Duplicate class names can cause string relationship resolution to select
    the wrong model.
    """

    name_mappers: dict[str, list[Any]] = defaultdict(list)

    for mapper in get_mappers():
        name_mappers[mapper.class_.__name__].append(mapper)

    duplicates = {
        class_name: mappers
        for class_name, mappers in name_mappers.items()
        if len(mappers) > 1
    }

    if not duplicates:
        report.pass_check("No duplicate mapped class names were found")
        return

    for class_name, mappers in sorted(duplicates.items()):
        module_names = sorted(
            mapper.class_.__module__
            for mapper in mappers
        )

        report.fail(
            f"Mapped class name '{class_name}' exists in multiple modules: "
            f"{', '.join(module_names)}"
        )


def check_foreign_key_targets(report: AuditReport) -> None:
    """Verify that every foreign key resolves to an existing column."""

    checked_count = 0

    for table in db.metadata.tables.values():
        for foreign_key in table.foreign_keys:
            checked_count += 1

            try:
                target_column = foreign_key.column
            except (NoReferencedTableError, NoReferencedColumnError) as exc:
                report.fail(
                    f"Invalid foreign key in "
                    f"{table.fullname}.{foreign_key.parent.name}: {exc}"
                )
                continue
            except Exception as exc:
                report.fail(
                    f"Could not resolve foreign key in "
                    f"{table.fullname}.{foreign_key.parent.name}: "
                    f"{exc.__class__.__name__}: {exc}"
                )
                continue

            target_table = target_column.table.fullname

            if target_table not in db.metadata.tables:
                report.fail(
                    f"Foreign key {table.fullname}."
                    f"{foreign_key.parent.name} targets an unregistered table: "
                    f"{target_table}"
                )

    if not report.errors:
        report.pass_check(
            f"All {checked_count} foreign-key targets resolved successfully"
        )


def check_foreign_key_constraint_names(report: AuditReport) -> None:
    """
    Report unnamed foreign-key constraints.

    Named constraints make Alembic migrations and future schema changes
    easier to maintain.
    """

    unnamed_foreign_keys: list[str] = []

    for table in db.metadata.tables.values():
        for foreign_key in table.foreign_keys:
            constraint_name = foreign_key.constraint.name

            if not constraint_name:
                unnamed_foreign_keys.append(
                    f"{table.fullname}.{foreign_key.parent.name}"
                )

    if not unnamed_foreign_keys:
        report.pass_check("All foreign-key constraints have explicit names")
        return

    for column_name in sorted(unnamed_foreign_keys):
        report.warn(
            f"Foreign-key constraint has no explicit name: {column_name}"
        )


def check_back_populates_pairs(report: AuditReport) -> None:
    """
    Verify every declared back_populates property has a valid reverse side.
    """

    checked_pairs: set[tuple[str, str, str, str]] = set()
    pair_count = 0

    for mapper in get_mappers():
        source_class = mapper.class_

        for relationship in mapper.relationships:
            reverse_name = relationship.back_populates

            if not reverse_name:
                continue

            target_mapper = relationship.mapper
            target_class = target_mapper.class_

            pair_identity = tuple(
                sorted(
                    (
                        f"{source_class.__module__}."
                        f"{source_class.__name__}.{relationship.key}",
                        f"{target_class.__module__}."
                        f"{target_class.__name__}.{reverse_name}",
                    )
                )
            )

            normalized_identity = (
                pair_identity[0],
                pair_identity[1],
                "",
                "",
            )

            if normalized_identity in checked_pairs:
                continue

            checked_pairs.add(normalized_identity)
            pair_count += 1

            try:
                reverse_property = target_mapper.get_property(
                    reverse_name,
                    _configure_mappers=False,
                )
            except Exception as exc:
                report.fail(
                    f"{source_class.__name__}.{relationship.key} declares "
                    f"back_populates='{reverse_name}', but "
                    f"{target_class.__name__}.{reverse_name} does not exist: "
                    f"{exc}"
                )
                continue

            if not isinstance(
                reverse_property,
                RelationshipProperty,
            ):
                report.fail(
                    f"{target_class.__name__}.{reverse_name} is not a "
                    f"relationship property"
                )
                continue

            if reverse_property.mapper.class_ is not source_class:
                report.fail(
                    f"{source_class.__name__}.{relationship.key} points to "
                    f"{target_class.__name__}, but reverse property "
                    f"{target_class.__name__}.{reverse_name} points to "
                    f"{reverse_property.mapper.class_.__name__}"
                )

            reverse_back_populates = reverse_property.back_populates

            if (
                reverse_back_populates
                and reverse_back_populates != relationship.key
            ):
                report.fail(
                    f"Relationship pair mismatch: "
                    f"{source_class.__name__}.{relationship.key} uses "
                    f"back_populates='{reverse_name}', but "
                    f"{target_class.__name__}.{reverse_name} uses "
                    f"back_populates='{reverse_back_populates}'"
                )

    if not any(
        "back_populates" in error
        or "Relationship pair mismatch" in error
        for error in report.errors
    ):
        report.pass_check(
            f"All {pair_count} back_populates relationship pairs are valid"
        )


def check_metadata_dependency_order(report: AuditReport) -> None:
    """Ensure SQLAlchemy can calculate table dependency order."""

    try:
        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always", SAWarning)
            sorted_tables = list(db.metadata.sorted_tables)

        dependency_warnings = [
            str(item.message)
            for item in caught_warnings
            if issubclass(item.category, SAWarning)
        ]

    except Exception as exc:
        report.fail(
            "Could not calculate metadata dependency order: "
            f"{exc.__class__.__name__}: {exc}"
        )
        return

    if dependency_warnings:
        for warning_message in dependency_warnings:
            report.warn(
                f"Metadata dependency warning: {warning_message}"
            )

    table_names = [table.fullname for table in sorted_tables]

    report.pass_check(
        f"Metadata dependency order calculated for "
        f"{len(table_names)} tables"
    )


def check_unmapped_metadata_tables(report: AuditReport) -> None:
    """
    Detect metadata tables that do not have a mapped ORM class.

    Association tables may legitimately be unmapped, so they are warnings
    rather than errors.
    """

    mapped_table_names = {
        mapper.local_table.fullname
        for mapper in get_mappers()
        if mapper.local_table is not None
    }

    metadata_table_names = set(db.metadata.tables.keys())

    unmapped_tables = sorted(
        metadata_table_names - mapped_table_names
    )

    if not unmapped_tables:
        report.pass_check("Every metadata table has a mapped ORM class")
        return

    for table_name in unmapped_tables:
        report.warn(
            f"Metadata table has no direct mapped class: {table_name}"
        )


def check_forbidden_model_references(report: AuditReport) -> None:
    """
    Detect old table and model names that must not remain in app/models.
    """

    models_directory = PROJECT_ROOT / "app" / "models"

    forbidden_tokens = {
        "cricket_matches": (
            "Use the matches table; CricketMatch.__tablename__ must be "
            "'matches'."
        ),
        "seasons.id": (
            "Season was replaced by TournamentEdition."
        ),
        "season_stats": (
            "Season statistics were replaced by edition statistics."
        ),
        "SeasonStats": (
            "SeasonStats must not remain imported or declared."
        ),
        "from .season_stats": (
            "Remove the old SeasonStats package import."
        ),
    }

    matches_found = 0

    for python_file in sorted(models_directory.rglob("*.py")):
        if "__pycache__" in python_file.parts:
            continue

        try:
            content = python_file.read_text(
                encoding="utf-8",
            )
        except UnicodeDecodeError:
            report.warn(
                f"Could not decode model file as UTF-8: {python_file}"
            )
            continue

        relative_path = python_file.relative_to(PROJECT_ROOT)

        for line_number, line in enumerate(
            content.splitlines(),
            start=1,
        ):
            for token, reason in forbidden_tokens.items():
                if token not in line:
                    continue

                matches_found += 1

                report.fail(
                    f"Forbidden reference '{token}' found at "
                    f"{relative_path}:{line_number}. {reason}"
                )

    if matches_found == 0:
        report.pass_check(
            "No old cricket_matches or season model references were found"
        )


def print_registered_models() -> None:
    """Print every mapped model and table for easier debugging."""

    print("\n" + "=" * 78)
    print("REGISTERED MODEL MAPPINGS")
    print("=" * 78)

    for mapper in get_mappers():
        model_class = mapper.class_
        table = mapper.local_table

        table_name = (
            table.fullname
            if table is not None
            else "<no local table>"
        )

        print(
            f"{model_class.__module__}.{model_class.__name__:<35} "
            f"-> {table_name}"
        )


def print_table_dependency_order() -> None:
    """Print the order SQLAlchemy calculated for table creation."""

    print("\n" + "=" * 78)
    print("TABLE DEPENDENCY ORDER")
    print("=" * 78)

    for index, table in enumerate(
        db.metadata.sorted_tables,
        start=1,
    ):
        print(f"{index:>3}. {table.fullname}")


def run_audit() -> int:
    """Run all model audits and return an operating-system exit code."""

    report = AuditReport()

    print("=" * 78)
    print("CRICPRO SQLALCHEMY MODEL AUDIT")
    print("=" * 78)

    mapper_configuration_passed = check_mapper_configuration(
        report,
    )

    if not mapper_configuration_passed:
        report.print_summary()
        return 1

    check_mapper_count(report)
    check_required_tables(report)
    check_duplicate_table_mappers(report)
    check_duplicate_model_names(report)
    check_foreign_key_targets(report)
    check_foreign_key_constraint_names(report)
    check_back_populates_pairs(report)
    check_metadata_dependency_order(report)
    check_unmapped_metadata_tables(report)
    check_forbidden_model_references(report)

    print_registered_models()
    print_table_dependency_order()
    report.print_summary()

    return 1 if report.errors else 0


if __name__ == "__main__":
    raise SystemExit(run_audit())