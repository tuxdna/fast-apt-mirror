# Known Issues

## `apt-select -C IN` fails on Ubuntu 26.04 ("resolute") with `SourcesFileError: Error finding current main URI`

### Symptom

Running `uv run apt-select -C IN` raises:

```
apt_select.apt.SourcesFileError: Error finding current main URI in /etc/apt/sources.list
Skipping file generation
```

### Root cause

Same underlying issue as the `apt-smart` failure below: `apt_select.apt.AptSources.set_current_archives()`
(`apt_select/apt.py`) only reads and parses the legacy one-line `/etc/apt/sources.list` file via
`__set_sources_lines()`/`__get_current_archives()`. It never looks at deb822 `.sources` files. On
Ubuntu 26.04, `/etc/apt/sources.list` contains only a comment pointing to
`/etc/apt/sources.list.d/ubuntu.sources`, so `apt-select` finds no `deb` line to extract the current
mirror URL from and raises `SourcesFileError`.

This is an upstream limitation of `apt-select` (does not support deb822 sources), not a bug in
`fast_apt_mirror`.

### Possible workarounds

- Patch/vendor a fixed copy of `apt_select` that also parses deb822 `.sources` files.
- **Implemented**: `fast-apt-mirror select` runs `apt-select` against a generated legacy
  sources list without ever touching `/etc/apt/sources.list`. It monkeypatches
  `apt_select.apt.Sources._CONFIG_PATH` (there's no CLI option for it upstream) to a temp
  file built from the deb822 `.sources` files, then forwards all arguments to `apt-select`,
  e.g. `uv run fast-apt-mirror select -C IN`.
- Track upstream (`apt-select` on PyPI/GitHub) for deb822 support.

## `apt-smart -b` fails on Ubuntu 26.04 ("resolute") with `OSError: Failed to determine the distribution codename`

### Symptom

Running `uv run apt-smart -b` raises:

```
OSError: Failed to determine the distribution codename using apt's package resource list!
```

### Root cause

`apt-smart==7.1.3` (the only runtime dependency of this project) cannot recognize current
Ubuntu releases:

1. **Sources list format**: `Updater.get_sources_list()` only reads the legacy
   `/etc/apt/sources.list` file. Ubuntu 26.04 ships APT sources in the new deb822 format at
   `/etc/apt/sources.list.d/ubuntu.sources`, leaving `/etc/apt/sources.list` with just a
   comment and no `deb ...` lines. `apt-smart` never parses `.sources` files, so it finds no
   candidate line to extract a codename from.
2. **Stale release database**: even if the sources list were parsed correctly, apt-smart's
   hardcoded release table (`apt_smart/releases.py`) only goes up to Ubuntu 20.10
   ("Groovy Gorilla"). It has no entries for 22.04 ("jammy"), 24.04 ("noble"), or
   26.04 ("resolute"), so codename lookups for any newer release fail regardless.

This is an upstream limitation of `apt-smart` (last published to PyPI in 2022), not a bug
in `fast_apt_mirror`.

### Verifying the environment

```
$ cat /etc/os-release
VERSION_CODENAME=resolute
UBUNTU_CODENAME=resolute

$ ls /etc/apt/sources.list.d/
ubuntu.sources

$ cat /etc/apt/sources.list
# Ubuntu sources have moved to /etc/apt/sources.list.d/ubuntu.sources
```

### Possible workarounds (not yet implemented)

- Patch/vendor a fixed copy of `apt_smart` that:
  - parses deb822 `.sources` files in addition to legacy one-line `sources.list` files, and
  - adds missing Ubuntu release entries (jammy, noble, resolute, etc.) to its release table.
- Pin `distribution_codename`/`distributor_id` manually before calling into `apt-smart`'s
  `Updater`, bypassing its auto-detection entirely.
- Track upstream (`apt-smart` on PyPI/GitHub) for a release that adds deb822 and newer
  Ubuntu release support.
