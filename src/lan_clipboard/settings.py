from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class Settings:
    host: str = "127.0.0.1"
    port: int = 8787
    token: str | None = None


def load_settings(argv: Sequence[str] | None = None) -> Settings:
    parser = argparse.ArgumentParser(description="Run the LAN clipboard web app.")
    parser.add_argument("--host", default=os.getenv("LAN_CLIPBOARD_HOST", "127.0.0.1"))
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.getenv("LAN_CLIPBOARD_PORT", "8787")),
    )
    parser.add_argument("--token", default=os.getenv("LAN_CLIPBOARD_TOKEN"))
    args = parser.parse_args(argv)
    token = args.token if args.token else None
    return Settings(host=args.host, port=args.port, token=token)

