import argparse
import sys
from pathlib import Path

from fast_apt_mirror.apt_select_bridge import run_apt_select
from fast_apt_mirror.legacy_sources import discover_sources_files, generate_legacy_sources_list


def _generate(args: argparse.Namespace) -> None:
    paths = args.sources or discover_sources_files()
    if not paths:
        raise SystemExit("No deb822 .sources files found")

    content = generate_legacy_sources_list(paths)
    if args.output:
        args.output.write_text(content)
        print(f"Wrote legacy sources list to {args.output}")
    else:
        print(content, end="")


def main() -> None:
    argv = sys.argv[1:]

    # Forward everything after "select" straight to apt-select, bypassing argparse:
    # argparse subparsers mishandle REMAINDER args that look like options (e.g. -C).
    if argv and argv[0] == "select":
        run_apt_select(argv[1:])
        return

    parser = argparse.ArgumentParser(
        prog="fast-apt-mirror",
        description=(
            "Generate a legacy-format apt sources.list from deb822 .sources files, "
            "for use with tools (apt-select, apt-smart) that don't support deb822."
        ),
    )
    subparsers = parser.add_subparsers(dest="command")

    generate_parser = subparsers.add_parser(
        "generate", help="convert deb822 .sources files to legacy format (default)"
    )
    generate_parser.add_argument(
        "sources",
        nargs="*",
        type=Path,
        help="deb822 .sources files to convert (default: all files in /etc/apt/sources.list.d/)",
    )
    generate_parser.add_argument(
        "-o", "--output", type=Path, help="write output to this path instead of stdout"
    )

    subparsers.add_parser(
        "select",
        help="run apt-select against a generated legacy sources.list (no /etc/apt changes)",
    )

    # Default to "generate" when invoked with no subcommand, for backward compatibility.
    if not argv or argv[0] not in ("generate", "select", "-h", "--help"):
        argv = ["generate", *argv]

    args = parser.parse_args(argv)
    _generate(args)
