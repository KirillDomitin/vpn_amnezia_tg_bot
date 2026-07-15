import asyncio
import sys

from vpn_bot.config.settings import Settings


async def main() -> None:
    settings = Settings()
    print(f"vpn-bot starting (log_level={settings.log_level})")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)
