import logging
import sys

from .agent import run

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def main():
    try:
        run()
    except Exception:
        logging.getLogger(__name__).exception("Agent failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
