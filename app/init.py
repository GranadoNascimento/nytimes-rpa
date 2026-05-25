from __future__ import annotations

import os
from pathlib import Path

from openpyxl import load_workbook
from playwright.sync_api import sync_playwright


def _load_config() -> dict:
    config_path = Path(
        "Data/Input/Config.xlsx"
    )

    if not config_path.exists():
        raise FileNotFoundError(
            "Arquivo Config.xlsx não encontrado"
        )

    workbook = load_workbook(
        config_path,
        data_only=True,
    )

    config = {}

    for sheet_name in workbook.sheetnames:

        sheet = workbook[sheet_name]

        for row in sheet.iter_rows(
            min_row=2,
            values_only=True,
        ):

            key = row[0]
            value = row[1]

            if key is not None:
                config[
                    str(key).strip()
                ] = value

    config["BaseUrl"] = (
        config.get("BaseUrl")
        or "https://www.nytimes.com/"
    )

    config["SearchPhrase"] = (
        config.get("SearchPhrase")
        or "AI"
    )

    config["Sections"] = (
        config.get("Sections")
        or ""
    )

    config["Months"] = int(
        config.get("Months")
        or 1
    )

    config["OutputExcelPath"] = (
        config.get("OutputExcelPath")
        or "Data/Output/noticias.xlsx"
    )

    config["ImagesFolder"] = (
        config.get("ImagesFolder")
        or "Data/Output/Images"
    )

    config["BrowserType"] = (
        config.get("BrowserType")
        or "Chrome"
    )

    config["MaxResults"] = int(
        config.get("MaxResults")
        or 50
    )

    config["MaxShowMoreClicks"] = int(
        config.get("MaxShowMoreClicks")
        or 15
    )

    return config


def initialize() -> dict:

    config = _load_config()

    Path("Data/Input").mkdir(
        parents=True,
        exist_ok=True,
    )

    Path("Data/Output").mkdir(
        parents=True,
        exist_ok=True,
    )

    Path("Data/Temp").mkdir(
        parents=True,
        exist_ok=True,
    )

    Path(
        str(config["ImagesFolder"])
    ).mkdir(
        parents=True,
        exist_ok=True,
    )

    is_docker = (
        os.getenv(
            "RUNNING_IN_DOCKER",
            "false"
        ).lower() == "true"
    )

    playwright = sync_playwright().start()

    browser = playwright.chromium.launch(
        headless=is_docker,
        slow_mo=0 if is_docker else 50,
        args=[
            "--disable-blink-features=AutomationControlled",
            "--disable-dev-shm-usage",
            "--no-sandbox",
        ],
    )

    browser_context = browser.new_context(
        viewport={
            "width": 1920,
            "height": 1080,
        },
        locale="en-US",
        timezone_id="America/New_York",
        user_agent=(
            "Mozilla/5.0 "
            "(Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 "
            "(KHTML, like Gecko) "
            "Chrome/122.0.0.0 "
            "Safari/537.36"
        ),
    )

    page = browser_context.new_page()

    page.set_default_timeout(
        60000
    )

    print(
        "INIT - Configuração carregada"
    )

    print(
        f"INIT - SearchPhrase: {config['SearchPhrase']}"
    )

    return {
        "config": config,
        "playwright": playwright,
        "browser": browser,
        "context": browser_context,
        "page": page,
    }