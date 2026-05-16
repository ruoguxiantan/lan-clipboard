# LAN Clipboard

LAN Clipboard is a small Python web app for sharing one text clipboard across devices on the same local network.

One machine starts the service. Phones, tablets, and other computers on the LAN open the page in a browser, then read, paste, copy, or clear the shared text. Updates are pushed to open browsers through WebSocket.

## Features

- Browser-based shared clipboard for LAN devices
- FastAPI REST API for reading, updating, and clearing text
- WebSocket live updates across connected browsers
- Optional access token for trusted local networks
- In-memory state with no database required
- Packaged and run with `uv`

## Requirements

- Python 3.12 or newer
- `uv`

## Setup

```bash
uv sync
```

## Run

Start the server on all network interfaces:

```bash
uv run lan-clipboard --host 0.0.0.0 --port 8787
```

Open the app on the host machine:

```text
http://127.0.0.1:8787
```

Open it from another device on the same LAN:

```text
http://<host-lan-ip>:8787
```

On macOS, you can usually find the Wi-Fi IP address in System Settings, or with:

```bash
ipconfig getifaddr en0
```

## Optional Token

Set a token to reduce accidental access inside the LAN:

```bash
LAN_CLIPBOARD_TOKEN=change-me uv run lan-clipboard --host 0.0.0.0 --port 8787
```

Then open:

```text
http://<host-lan-ip>:8787/?token=change-me
```

API clients can also send:

```text
X-Clipboard-Token: change-me
```

## API

Read the current clipboard:

```bash
curl http://127.0.0.1:8787/api/clipboard
```

Update the clipboard:

```bash
curl -X PUT http://127.0.0.1:8787/api/clipboard \
  -H 'Content-Type: application/json' \
  -d '{"text":"hello lan"}'
```

Clear the clipboard:

```bash
curl -X DELETE http://127.0.0.1:8787/api/clipboard
```

Health check:

```bash
curl http://127.0.0.1:8787/health
```

## Project Structure

```text
lan-clipboard/
  pyproject.toml
  uv.lock
  README.md
  src/lan_clipboard/
    main.py
    settings.py
    clipboard_store.py
    static/
      app.js
      style.css
    templates/
      index.html
  tests/
    test_api.py
    test_clipboard_store.py
```

## Tests

```bash
uv run pytest
```

## License

MIT License. See [LICENSE](LICENSE).

## Notes

This project is designed for trusted local networks. The optional token is a lightweight access guard, not a replacement for a full authentication system.

Clipboard content is stored in memory. Restarting the service clears the current shared text.
