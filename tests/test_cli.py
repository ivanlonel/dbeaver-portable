"""Tests for the command line's extension and driver selection."""

import io

import pytest

from dbeaver_portable import PortableError, cli
from dbeaver_portable.distribution import Feature

GIT = Feature("org.jkiss.dbeaver.git.feature.feature.group", "1", "DBeaver Git support")
OFFICE = Feature(
    "org.jkiss.dbeaver.ext.office.feature.feature.group", "1", "DBeaver Office Support"
)
FEATURES = [GIT, OFFICE]
LISTED = [(("duckdb", "duckdb_jdbc"), "DuckDB"), (("postgresql", "postgres-jdbc"), "PostgreSQL")]


def test_choose_drivers_from_arguments() -> None:
    """Take 'none', 'all' or known PROVIDER/DRIVER pairs; reject bare ids and unknown drivers."""
    assert not cli._choose_drivers(["none"], LISTED, [])
    assert cli._choose_drivers(["ALL"], LISTED, []) == [key for key, _ in LISTED]
    assert cli._choose_drivers(["duckdb/duckdb_jdbc"], LISTED, []) == [("duckdb", "duckdb_jdbc")]
    with pytest.raises(PortableError, match="PROVIDER/DRIVER"):
        cli._choose_drivers(["duckdb_jdbc"], LISTED, [])
    with pytest.raises(PortableError, match="x/y"):
        cli._choose_drivers(["duckdb/duckdb_jdbc", "x/y"], LISTED, [])


def test_choose_drivers_without_a_terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ask nothing and add no drivers when stdin is not a terminal."""
    monkeypatch.setattr("sys.stdin", io.StringIO())
    assert not cli._choose_drivers(None, LISTED, [])


def test_driver_choices_disable_data_source_drivers() -> None:
    """Show the drivers of chosen data sources as already included."""
    choices = cli._driver_choices(LISTED, [("postgresql", "postgres-jdbc")])
    assert [(choice.value, bool(choice.disabled)) for choice in choices] == [
        (("duckdb", "duckdb_jdbc"), False),
        (("postgresql", "postgres-jdbc"), True),
    ]


def test_choose_extensions_from_arguments() -> None:
    """Take 'none', 'all', short ids or full unit ids; reject unknown extensions."""
    assert not cli._choose_extensions(["none"], FEATURES)
    assert cli._choose_extensions(["ALL"], FEATURES) == FEATURES
    assert cli._choose_extensions(["office"], FEATURES) == [OFFICE]
    assert cli._choose_extensions(["git", GIT.unit_id], FEATURES) == [GIT]
    with pytest.raises(PortableError, match="debug"):
        cli._choose_extensions(["git", "debug"], FEATURES)


def test_choose_extensions_without_a_terminal(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ask nothing and install every extension when stdin is not a terminal."""
    monkeypatch.setattr("sys.stdin", io.StringIO())
    assert cli._choose_extensions(None, FEATURES) == FEATURES
