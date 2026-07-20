# pyTorXy v2

Fork of [pyTorXy](https://github.com/stv0gruber/pyTorXy) — Modern Tor Proxy Manager built with PyQt6.

## Features

- Start/Stop Tor with one click
- All proxy types: SOCKS4, SOCKS5, HTTP, HTTPS
- HTTP/HTTPS via built-in Privoxy integration
- Bridge support: obfs4, snowflake, webtunnel, meek-azure
- Dark/Light themes (Catppuccin Mocha)
- Real-time Tor log output
- Exit node country selection
- Minimize to tray
- System tray with quick access

## Requirements

- Python 3.10+
- PyQt6
- Tor (`sudo pacman -S tor`)
- Privoxy (for HTTP/HTTPS proxy, `sudo pacman -S privoxy`)
- obfs4proxy (for obfs4 bridges)
- snowflake-client (for snowflake bridges)

## Installation

### Arch Linux (AUR)

```bash
sudo pacman -U pytorxy-2.0.0-1-any.pkg.tar.zst
```

### Manual

```bash
python3 -m pip install PyQt6
python3 pytorxy.py
```

## Configuration

Configuration is stored in `~/.config/pytorxy/`:
- `torrc` - Tor configuration
- `bridges.json` - Saved bridges

## Credits

- Original project: [stv0gruber/pyTorXy](https://github.com/stv0gruber/pyTorXy)
- Fork author: [VaVsta](https://t.me/vavsta)

## License

MIT - see [LICENSE](LICENSE) for details.

Based on [pyTorXy](https://github.com/stv0gruber/pyTorXy) by stv0gruber.
