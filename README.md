# fast-apt-mirror

Find and switch to the fastest Ubuntu apt mirror, using [`apt-select`](https://github.com/jblakeman/apt-select)
and [`apt-smart`](https://github.com/xolox/python-apt-smart) under the hood.

On Ubuntu 24.04+, APT sources live in the new deb822 format
(`/etc/apt/sources.list.d/*.sources`). Neither `apt-select` nor `apt-smart` understands that
format — they only read the legacy `/etc/apt/sources.list`. `fast-apt-mirror` bridges the gap by
converting deb822 sources to the legacy format on the fly, without ever touching your real
`/etc/apt/sources.list`. See [docs/known-issues.md](docs/known-issues.md) for details.

## Installation

```bash
uv sync
```

## Usage

### Find the fastest mirror (`select`)

Runs `apt-select` against a temporary legacy-format sources list generated from your deb822
`.sources` files, then forwards all arguments to it:

```bash
uv run fast-apt-mirror select -C IN
```

Any `apt-select` option works here (see `apt-select --help`), e.g. `-t 3` for the top 3 mirrors
or `-c` to choose interactively. `apt-select` writes its resulting `sources.list` to the current
directory, as it normally would.

### Convert deb822 sources to legacy format (`generate`)

```bash
# Print the legacy-format equivalent of /etc/apt/sources.list.d/*.sources to stdout
uv run fast-apt-mirror generate

# Or run with no subcommand at all (defaults to `generate`)
uv run fast-apt-mirror

# Convert specific files, and write to a file instead of stdout
uv run fast-apt-mirror generate /etc/apt/sources.list.d/ubuntu.sources -o /tmp/sources.list
```

## Known issues

See [docs/known-issues.md](docs/known-issues.md).

## License

Licensed under the Apache License, Version 2.0.
