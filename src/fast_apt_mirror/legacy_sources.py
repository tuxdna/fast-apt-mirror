"""Convert deb822 ``.sources`` files into legacy one-line ``sources.list`` format.

Ubuntu 24.04+ ships APT sources in the deb822 format (``/etc/apt/sources.list.d/*.sources``),
which older tools such as ``apt-select``/``apt-smart`` cannot parse. This module generates an
equivalent legacy-format file so those tools can find the current mirror URI.
"""

from pathlib import Path

DEFAULT_SOURCES_DIR = Path("/etc/apt/sources.list.d")


def parse_deb822(text: str) -> list[dict[str, str]]:
    """Parse deb822 stanzas (RFC822-style, blank-line separated) into dicts."""
    stanzas: list[dict[str, str]] = []
    current: dict[str, list[str]] = {}
    current_key: str | None = None

    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if not line.strip():
            if current:
                stanzas.append({k: " ".join(v) for k, v in current.items()})
                current = {}
                current_key = None
            continue
        if line[0] in (" ", "\t") and current_key is not None:
            current[current_key].append(line.strip())
            continue
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        current_key = key.strip()
        current[current_key] = [value.strip()] if value.strip() else []

    if current:
        stanzas.append({k: " ".join(v) for k, v in current.items()})

    return stanzas


def stanza_to_legacy_lines(stanza: dict[str, str]) -> list[str]:
    """Expand one deb822 stanza into `deb URI suite component...` lines."""
    types = stanza.get("Types", "deb").split() or ["deb"]
    uris = stanza.get("URIs", "").split()
    suites = stanza.get("Suites", "").split()
    components = stanza.get("Components", "").split()

    lines = []
    for deb_type in types:
        for uri in uris:
            for suite in suites:
                line = f"{deb_type} {uri} {suite}"
                if components:
                    line += " " + " ".join(components)
                lines.append(line)
    return lines


def generate_legacy_sources_list(paths: list[Path]) -> str:
    """Read deb822 ``.sources`` files and return their legacy-format equivalent."""
    lines: list[str] = []
    for path in paths:
        for stanza in parse_deb822(path.read_text()):
            lines.extend(stanza_to_legacy_lines(stanza))
    return "\n".join(lines) + ("\n" if lines else "")


def discover_sources_files(sources_dir: Path = DEFAULT_SOURCES_DIR) -> list[Path]:
    """Return all deb822 ``.sources`` files in the given directory, sorted."""
    return sorted(sources_dir.glob("*.sources"))
