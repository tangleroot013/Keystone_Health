"""Plugin loader utilities with safe YAML/dict fallback."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class LoadedPlugin:
    """Metadata for a loaded audit rule plugin."""

    name: str
    enabled: bool = True
    config: dict[str, Any] | None = None


def load_plugins(plugin_dir: str | Path | None = None) -> list[LoadedPlugin]:
    """Discover and load plugins from a directory if present."""
    if plugin_dir is None:
        return []
    path = Path(plugin_dir)
    if not path.exists() or not path.is_dir():
        return []
    plugins: list[LoadedPlugin] = []
    for item in sorted(path.glob("*.py")):
        if item.name.startswith("_"):
            continue
        plugins.append(LoadedPlugin(name=item.stem, enabled=True, config={"path": str(item)}))
    return plugins
