from __future__ import annotations

from urllib.parse import urljoin

from bs4 import BeautifulSoup

from app.utils import (
    is_inside_period,
    parse_news_date,
)


def _accept_cookies(page) -> None:
    selectors = [
        'button:has-text("Accept all")',
        'button[data-testid="GDPR-accept"]',
        'button:has-text("Accept")',
    ]

    for selector in selectors:
        try:
            button = page.locator(selector).last

            if button.is_visible(timeout=5000):
                button.click(timeout=5000)
                page.wait_for_timeout(3000)
                print("GET TRANSACTION DATA - Cookies aceitos")
                return
        except Exception:
            continue

    print("GET TRANSACTION DATA - Banner de cookies não encontrado")


def _open_search(page) -> None:
    selectors = [
        'button[aria-label="Search"]',
        'button[data-testid="search-button"]',
        'svg[data-testid="search-icon"]',
    ]

    for selector in selectors:
        try:
            page.locator(selector).first.click(timeout=5000)
            page.wait_for_timeout(2000)
            print("GET TRANSACTION DATA - Lupa clicada")
            return
        except Exception:
            continue

    raise Exception("Não conseguiu abrir busca")


def _execute_search(page, search_phrase: str) -> None:
    search_input = page.locator('input[name="query"]').first

    search_input.wait_for(timeout=10000)
    search_input.click()
    page.wait_for_timeout(500)

    search_input.fill(search_phrase)
    page.wait_for_timeout(1000)

    search_input.press("Enter")

    print(f"GET TRANSACTION DATA - Pesquisa executada: {search_phrase}")

    page.wait_for_load_state(
        "domcontentloaded",
        timeout=60000,
    )

    page.wait_for_timeout(4000)


def _apply_sort_newest(page) -> None:
    try:
        page.get_by_text(
            "Sort by",
            exact=False,
        ).click(timeout=10000)

        page.wait_for_timeout(1000)

        page.get_by_text(
            "Newest",
            exact=False,
        ).click(timeout=10000)

        page.wait_for_timeout(3000)

        print("GET TRANSACTION DATA - Ordenação Newest aplicada")
        return

    except Exception:
        pass

    current_url = page.url

    if "sort=newest" not in current_url:
        separator = "&" if "?" in current_url else "?"

        page.goto(
            current_url + separator + "sort=newest",
            wait_until="domcontentloaded",
            timeout=60000,
        )

        page.wait_for_timeout(3000)

    print("GET TRANSACTION DATA - Ordenação Newest aplicada por URL")


def _get_sections(config: dict) -> list[str]:
    sections = config.get("Sections", "")

    if not sections:
        return []

    return [
        section.strip()
        for section in str(sections).split(",")
        if section.strip()
    ]


def _apply_section_filters(page, config: dict) -> None:
    sections = _get_sections(config)

    if not sections:
        return

    print(
        f"GET TRANSACTION DATA - Aplicando Sections antes do Show More: {sections}"
    )

    page.wait_for_timeout(3000)
    page.mouse.wheel(0, 800)
    page.wait_for_timeout(2000)

    opened = False

    caret_selectors = [
        '#search-sections span[data-testid="dropdown-shell-caret"]',
        'button#search-sections span[data-testid="dropdown-shell-caret"]',
        'span[data-testid="dropdown-shell-caret"]',
    ]

    for selector in caret_selectors:
        try:
            caret = page.locator(selector).first

            caret.wait_for(
                state="attached",
                timeout=20000,
            )

            caret.scroll_into_view_if_needed()
            page.wait_for_timeout(500)

            caret.click(timeout=10000)
            page.wait_for_timeout(2000)

            opened = True

            print("GET TRANSACTION DATA - Combo Section aberto pelo caret")
            break

        except Exception:
            continue

    if not opened:
        try:
            page.locator("#search-sections").click(timeout=10000)
            page.wait_for_timeout(2000)
            opened = True
            print("GET TRANSACTION DATA - Combo Section aberto pelo botão")
        except Exception:
            print("GET TRANSACTION DATA - Não conseguiu abrir combo")
            return

    for section in sections:
        clicked = False

        option_selectors = [
            f'li:has-text("{section}")',
            f'label:has-text("{section}")',
            f'button:has-text("{section}")',
            f'span:has-text("{section}")',
            f'div:has-text("{section}")',
        ]

        for selector in option_selectors:
            try:
                option = page.locator(selector).first

                option.wait_for(
                    state="visible",
                    timeout=10000,
                )

                option.scroll_into_view_if_needed()
                page.wait_for_timeout(500)

                option.click(timeout=5000)
                page.wait_for_timeout(1500)

                clicked = True

                print(f"GET TRANSACTION DATA - Section selecionada: {section}")

                break

            except Exception:
                continue

        if not clicked:
            print(f"GET TRANSACTION DATA - Não encontrou Section: {section}")

    try:
        page.keyboard.press("Escape")
        page.wait_for_timeout(1500)
    except Exception:
        pass

    try:
        page.locator('div[data-testid="search-bodega-result"]').first.wait_for(
            state="attached",
            timeout=30000,
        )
    except Exception:
        pass

    print("GET TRANSACTION DATA - Filtro Section finalizado")


def _extract_cards(html: str, config: dict) -> list[dict]:
    soup = BeautifulSoup(
        html,
        "html.parser",
    )

    cards = soup.select(
        'div[data-testid="search-bodega-result"]'
    )

    items = []

    for card in cards:
        title_el = card.select_one(
            'div[data-tpl="h"] a'
        )

        desc_el = card.select_one(
            'div[data-tpl="bo"]'
        )

        section_el = card.select_one(
            'div[data-tpl="la"]'
        )

        author_el = card.select_one(
            'div[data-tpl="ti"]'
        )

        date_el = card.select_one(
            'span[data-testid="todays-date"]'
        )

        img_el = card.select_one("img")

        if not title_el:
            continue

        if not date_el:
            continue

        title = title_el.get_text(
            " ",
            strip=True,
        )

        href = title_el.get(
            "href",
            "",
        )

        description = (
            desc_el.get_text(
                " ",
                strip=True,
            )
            if desc_el else ""
        )

        section = (
            section_el.get_text(
                " ",
                strip=True,
            )
            if section_el else ""
        )

        author = (
            author_el.get_text(
                " ",
                strip=True,
            )
            if author_el else ""
        )

        date_text = (
            date_el.get("aria-label")
            or date_el.get_text(
                " ",
                strip=True,
            )
        )

        news_date = parse_news_date(date_text)

        if not news_date:
            continue

        image_url = ""

        if img_el:
            image_url = (
                img_el.get("src")
                or img_el.get("data-src")
                or img_el.get(
                    "srcset",
                    "",
                ).split(" ")[0]
            )

        full_url = urljoin(
            config["BaseUrl"],
            href,
        )

        items.append({
            "title": title,
            "url": full_url,
            "date": news_date.isoformat(),
            "parsed_date": news_date,
            "description": description,
            "section": section,
            "author": author,
            "image_url": image_url,
        })

    return items


def _deduplicate(items: list[dict]) -> list[dict]:
    seen = set()
    unique_items = []

    for item in items:
        key = item["url"]

        if key in seen:
            continue

        seen.add(key)
        unique_items.append(item)

    return unique_items


def _get_items_inside_period(
    items: list[dict],
    months: int,
) -> list[dict]:
    return [
        item
        for item in items
        if is_inside_period(
            item.get("parsed_date"),
            months,
        )
    ]


def _should_continue_show_more(
    current_items: list[dict],
    months: int,
) -> bool:
    dated_items = [
        item
        for item in current_items
        if item.get("parsed_date") is not None
    ]

    if not dated_items:
        print("GET TRANSACTION DATA - Nenhuma data válida encontrada")
        return False

    oldest_item = min(
        dated_items,
        key=lambda item: item["parsed_date"],
    )

    oldest_date = oldest_item["parsed_date"]

    print(
        f"GET TRANSACTION DATA - Data mais antiga encontrada: {oldest_date}"
    )

    return is_inside_period(
        oldest_date,
        months,
    )


def _click_show_more(page) -> bool:
    selectors = [
        'button:has-text("Show More")',
        'button:has-text("Show more")',
    ]

    for selector in selectors:
        try:
            button = page.locator(selector).first

            if button.is_visible(timeout=3000):
                button.scroll_into_view_if_needed()
                page.wait_for_timeout(1000)

                button.click(timeout=10000)
                page.wait_for_timeout(4000)

                print("GET TRANSACTION DATA - Show More clicado")
                return True

        except Exception:
            continue

    return False


def get_transactions(context: dict) -> list[dict]:
    page = context["page"]
    config = context["config"]

    base_url = str(config["BaseUrl"]).rstrip("/")
    search_phrase = str(config["SearchPhrase"])
    months = int(config["Months"])

    max_results = int(
        config.get(
            "MaxResults",
            50,
        )
    )

    max_show_more_clicks = int(
        config.get(
            "MaxShowMoreClicks",
            15,
        )
    )

    print("GET TRANSACTION DATA - Iniciando busca")

    page.goto(
        base_url,
        wait_until="domcontentloaded",
        timeout=60000,
    )

    page.wait_for_timeout(4000)

    _accept_cookies(page)

    _open_search(page)

    _execute_search(
        page,
        search_phrase,
    )

    _apply_sort_newest(page)

    _apply_section_filters(
        page,
        config,
    )

    all_items = []
    previous_total = 0
    show_more_clicks = 0

    while True:
        html = page.content()

        current_items = _extract_cards(
            html,
            config,
        )

        all_items.extend(current_items)

        all_items = _deduplicate(all_items)

        inside_period_items = _get_items_inside_period(
            all_items,
            months,
        )

        print(
            f"GET TRANSACTION DATA - Coletadas: {len(all_items)} | "
            f"Dentro do período: {len(inside_period_items)} | "
            f"ShowMore: {show_more_clicks}/{max_show_more_clicks}"
        )

        if len(inside_period_items) >= max_results:
            print("GET TRANSACTION DATA - MaxResults atingido")
            break

        if len(all_items) == previous_total and show_more_clicks > 0:
            print("GET TRANSACTION DATA - Nenhuma notícia nova carregada")
            break

        previous_total = len(all_items)

        should_continue = _should_continue_show_more(
            current_items,
            months,
        )

        if not should_continue:
            print("GET TRANSACTION DATA - Datas fora do período")
            break

        if show_more_clicks >= max_show_more_clicks:
            print("GET TRANSACTION DATA - Limite Show More atingido")
            break

        clicked = _click_show_more(page)

        if not clicked:
            print("GET TRANSACTION DATA - Não encontrou Show More")
            break

        show_more_clicks += 1

    transactions = [
        {
            "title": item["title"],
            "url": item["url"],
            "date": item["date"],
            "description": item["description"],
            "image_url": item["image_url"],
        }
        for item in all_items
        if is_inside_period(
            item.get("parsed_date"),
            months,
        )
    ][:max_results]

    print(
        f"GET TRANSACTION DATA - Notícias finais: {len(transactions)}"
    )

    return transactions