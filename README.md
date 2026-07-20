# pyTorXy v2

Форк [pyTorXy](https://github.com/kfx0/pyTorXy) — GUI-менеджер прокси для Tor на PyQt6.

## Возможности

- Запуск/остановка Tor в один клик
- Все типы прокси: SOCKS4, SOCKS5, HTTP, HTTPS
- HTTP/HTTPS через встроенный Privoxy
- Поддержка мостов: obfs4, snowflake, webtunnel, meek-azure
- Темы: тёмная/светлая (Catppuccin Mocha)
- Лог Tor в реальном времени
- Выбор страны выходного узла
- Сворачивание в трей
- Быстрый доступ через иконку в трее

## Зависимости

- Python 3.10+
- PyQt6
- Tor (`sudo pacman -S tor`)
- Privoxy (для HTTP/HTTPS прокси, `sudo pacman -S privoxy`)
- obfs4proxy (для obfs4 мостов)
- snowflake-client (для snowflake мостов)

## Установка

### Arch Linux

```bash
sudo pacman -U pytorxy-2.0.0-1-any.pkg.tar.zst
```

### Вручную

```bash
python3 -m pip install PyQt6
python3 pytorxy.py
```

## Конфигурация

Конфигурация хранится в `~/.config/pytorxy/`:
- `torrc` — конфигурация Tor
- `bridges.json` — сохранённые мосты

## Благодарности

- Оригинальный проект: [kfx0/pyTorXy](https://github.com/kfx0/pyTorXy)
- Автор форка: [VaVsta](https://t.me/vavsta)

## Лицензия

MIT — см. [LICENSE](LICENSE).

На основе [pyTorXy](https://github.com/kfx0/pyTorXy) от kfx0.
