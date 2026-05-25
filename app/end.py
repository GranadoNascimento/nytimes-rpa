from __future__ import annotations

from pathlib import Path

import pandas as pd


def finish(results: list[dict], context: dict) -> None:
    config = context["config"]

    output_excel = (
        config.get("OutputExcelPath")
        or config.get("output_excel")
        or "Data/Output/result.xlsx"
    )

    output_path = Path(output_excel)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    columns = [
        "title",
        "date",
        "description",
        "image_name",
        "phrase_count",
        "contains_money",
        "url",
    ]

    df = pd.DataFrame(results)

    for column in columns:
        if column not in df.columns:
            df[column] = ""

    df = df[columns]

    df.to_excel(
        output_path,
        index=False
    )

    print(f"END PROCESS - Excel gerado: {output_path}")
    print(f"END PROCESS - Total de notícias processadas: {len(results)}")