# backend/app/core/logging.py

import logging
import sys

from app.core.config import settings


# ─────────────────────────────────────────
# MASKING
# ─────────────────────────────────────────

def mask_phone(phone: str) -> str:
    if not phone or len(phone) < 6:
        return "***"
    return phone[:5] + "***" + phone[-2:]
    # +998901234567 → +9989***67


def mask_email(email: str) -> str:
    if not email or "@" not in email:
        return "***"
    local, domain = email.split("@", 1)
    if len(local) <= 2:
        return f"***@{domain}"
    return f"{local[:2]}***@{domain}"
    # sardor@gmail.com → sa***@gmail.com


# ─────────────────────────────────────────
# LOGGER SETUP
# ─────────────────────────────────────────

def setup_logging() -> logging.Logger:
    logger = logging.getLogger("familyconnect")

    level = logging.ERROR if settings.is_production else logging.DEBUG
    logger.setLevel(level)

    if logger.handlers:
        logger.handlers.clear()

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)

    if settings.is_production:
        formatter = logging.Formatter(
            '{"time": "%(asctime)s", "level": "%(levelname)s", '
            '"module": "%(module)s", "message": "%(message)s"}',
            datefmt="%Y-%m-%d %H:%M:%S"
        )
    else:
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(module)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

    handler.setFormatter(formatter)
    logger.addHandler(handler)

    return logger


logger = setup_logging()