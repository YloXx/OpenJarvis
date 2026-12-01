"""Pearl crypto-mining is removed from this fork and must stay removed.

Upstream OpenJarvis ships an opt-in "Pearl" mining subsystem (`jarvis mine`,
`jarvis pearl`, a `[mining]` config section, and engine discovery that
registers a miner-backed engine from a sidecar file). This fork deletes it.
These tests fail if an upstream merge brings any of it back.
"""

from __future__ import annotations

import importlib.util
import warnings
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - Python < 3.11
    import tomli as tomllib

from click.testing import CliRunner

ROOT = Path(__file__).resolve().parent.parent


def test_mining_package_is_gone() -> None:
    assert importlib.util.find_spec("openjarvis.mining") is None
    assert not (ROOT / "src" / "openjarvis" / "mining").exists()


def test_cli_has_no_mining_commands() -> None:
    from openjarvis.cli import cli

    for name in ("mine", "pearl"):
        assert name not in cli.commands
        result = CliRunner().invoke(cli, [name, "--help"])
        assert result.exit_code != 0
        assert "No such command" in result.output


def test_no_miner_registry() -> None:
    import openjarvis.core.registry as registry

    assert not hasattr(registry, "MinerRegistry")


def test_engine_discovery_has_no_mining_hook() -> None:
    import openjarvis.engine._discovery as discovery

    assert not any("mining" in name for name in dir(discovery))


def test_mining_config_section_is_ignored(tmp_path: Path) -> None:
    from openjarvis.core.config import JarvisConfig, load_config

    cfg_path = tmp_path / "config.toml"
    cfg_path.write_text(
        '[mining]\nprovider = "cpu-pearl"\nwallet_address = "prl1qexample"\n'
    )
    load_config.cache_clear()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        cfg = load_config(cfg_path)
    load_config.cache_clear()

    assert "mining" not in JarvisConfig.__dataclass_fields__
    assert not hasattr(cfg, "mining")
    assert any("[mining]" in str(w.message) for w in caught)


def test_no_mining_extras() -> None:
    data = tomllib.loads((ROOT / "pyproject.toml").read_text())
    extras = data["project"]["optional-dependencies"]
    assert not [name for name in extras if "mining" in name or "pearl" in name]
