from __future__ import annotations

import os
import re
import unicodedata
from datetime import datetime
from pathlib import Path

import requests
from dateutil.relativedelta import relativedelta


def parse_news_date(date_text: str):
    if not date_text:
        return None

    date_text = str(date_text).strip()

    current_year = datetime.now().year

    formats = [
        "%B %d, %Y",
        "%b %d, %Y",
        "%B %d",
        "%b %d",
    ]

    for fmt in formats:
        try:
            parsed = datetime.strptime(
                date_text,
                fmt,
            )

            if "%Y" not in fmt:
                parsed = parsed.replace(
                    year=current_year
                )

            return parsed

        except Exception:
            continue

    relative_patterns = [
        r"(\d+)\s+minute",
        r"(\d+)\s+hour",
        r"(\d+)\s+day",
    ]

    for pattern in relative_patterns:
        match = re.search(
            pattern,
            date_text,
            re.IGNORECASE,
        )

        if not match:
            continue

        value = int(match.group(1))

        now = datetime.now()

        if "minute" in pattern:
            return now - relativedelta(minutes=value)

        if "hour" in pattern:
            return now - relativedelta(hours=value)

        if "day" in pattern:
            return now - relativedelta(days=value)

    return None


def is_inside_period(
    news_date,
    months: int,
) -> bool:

    if not news_date:
        return False

    today = datetime.now()

    limit_date = today - relativedelta(
        months=months - 1
    )

    limit_date = limit_date.replace(
        day=1,
        hour=0,
        minute=0,
        second=0,
        microsecond=0,
    )

    return news_date >= limit_date


def sanitize_file_name(file_name: str) -> str:
    file_name = unicodedata.normalize(
        "NFKD",
        file_name,
    )

    file_name = file_name.encode(
        "ascii",
        "ignore",
    ).decode("ascii")

    file_name = re.sub(
        r"[^\w\s-]",
        "",
        file_name,
    )

    file_name = re.sub(
        r"[-\s]+",
        "_",
        file_name,
    )

    return file_name[:120]


def normalize_text(text: str) -> str:
    text = text.lower()

    text = text.replace(
        "a.i.",
        "ai"
    )

    text = unicodedata.normalize(
        "NFKD",
        text,
    )

    text = text.encode(
        "ascii",
        "ignore",
    ).decode("ascii")

    return text


def count_phrase(
    text: str,
    phrase: str,
) -> int:

    if not text:
        return 0

    if not phrase:
        return 0

    normalized_text = normalize_text(text)

    normalized_phrase = normalize_text(phrase)

    matches = re.findall(
        re.escape(normalized_phrase),
        normalized_text,
        re.IGNORECASE,
    )

    return len(matches)


def contains_money(text: str) -> bool:
    if not text:
        return False

    patterns = [
        r"\$\s?\d+(?:[.,]\d+)*",
        r"US\$\s?\d+(?:[.,]\d+)*",
        r"\d+\s*dollars?",
        r"\d+\s*usd",
    ]

    for pattern in patterns:
        if re.search(
            pattern,
            text,
            re.IGNORECASE,
        ):
            return True

    return False


def download_image(
    image_url: str,
    images_folder: str,
    file_name: str,
) -> str:

    if not image_url:
        return ""

    try:
        Path(images_folder).mkdir(
            parents=True,
            exist_ok=True,
        )

        response = requests.get(
            image_url,
            timeout=30,
        )

        response.raise_for_status()

        full_path = os.path.join(
            images_folder,
            file_name,
        )

        with open(full_path, "wb") as file:
            file.write(response.content)

        return file_name

    except Exception as exc:
        print(
            f"DOWNLOAD IMAGE ERROR - {exc}"
        )

        return ""