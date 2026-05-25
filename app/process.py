from __future__ import annotations

from pathlib import Path

from app.utils import (
    contains_money,
    count_phrase,
    download_image,
    sanitize_file_name,
)


IMAGE_COUNTER = 1


def process_transaction(
    transaction: dict,
    context: dict,
    index: int = 0,
) -> dict:
    global IMAGE_COUNTER

    config = context["config"]

    title = transaction.get("title", "")
    date = transaction.get("date", "")
    description = transaction.get("description", "")
    image_url = transaction.get("image_url", "")
    news_url = transaction.get("url", "")

    search_phrase = str(
        config.get("SearchPhrase", "")
    )

    images_folder = str(
        config.get("ImagesFolder")
        or "Data/Output/Images"
    )

    Path(images_folder).mkdir(
        parents=True,
        exist_ok=True,
    )

    full_text = f"{title} {description}"

    phrase_count = count_phrase(
        full_text,
        search_phrase,
    )

    contains_money_value = contains_money(
        full_text
    )

    image_name = ""

    if image_url:
        safe_title = sanitize_file_name(title)

        image_name = f"{IMAGE_COUNTER}_{safe_title}.jpg"

        print(
            f"PROCESS TRANSACTION - Baixando imagem: {image_name}"
        )

        downloaded = download_image(
            image_url=image_url,
            images_folder=images_folder,
            file_name=image_name,
        )

        if downloaded:
            image_name = downloaded
            IMAGE_COUNTER += 1

            print(
                f"PROCESS TRANSACTION - Imagem baixada: {image_name}"
            )
        else:
            image_name = ""

            print(
                "PROCESS TRANSACTION - Falha ao baixar imagem"
            )
    else:
        print(
            "PROCESS TRANSACTION - Sem image_url no card"
        )

    return {
        "title": title,
        "date": date,
        "description": description,
        "image_name": image_name,
        "phrase_count": phrase_count,
        "contains_money": contains_money_value,
        "url": news_url,
    }