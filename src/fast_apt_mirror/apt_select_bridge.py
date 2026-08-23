"""Run apt-select against a generated legacy sources.list, without touching /etc/apt."""

import sys
import tempfile
from pathlib import Path

from fast_apt_mirror.legacy_sources import discover_sources_files, generate_legacy_sources_list


def run_apt_select(apt_select_args: list[str], sources: list[Path] | None = None) -> None:
    """Generate a legacy sources.list in a temp file and invoke apt-select against it.

    Monkeypatches apt_select's hardcoded config path since it offers no CLI option for one.
    """
    try:
        import apt_select.apt as apt_select_apt
        from apt_select.__main__ import apt_select as apt_select_main
    except ImportError as err:
        raise SystemExit(f"apt-select is not installed: {err}")

    paths = sources or discover_sources_files()
    if not paths:
        raise SystemExit("No deb822 .sources files found")

    content = generate_legacy_sources_list(paths)
    with tempfile.NamedTemporaryFile(
        "w", prefix="fast-apt-mirror-", suffix="-sources.list", delete=False
    ) as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    original_config_path = apt_select_apt.Sources._CONFIG_PATH
    original_argv = sys.argv
    apt_select_apt.Sources._CONFIG_PATH = tmp_path
    sys.argv = ["apt-select", *apt_select_args]
    try:
        apt_select_main()
    finally:
        apt_select_apt.Sources._CONFIG_PATH = original_config_path
        sys.argv = original_argv
        Path(tmp_path).unlink(missing_ok=True)
