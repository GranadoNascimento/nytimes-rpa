from __future__ import annotations

from app.init import initialize
from app.get_transaction import get_transactions
from app.process import process_transaction
from app.end import finish


def main() -> None:
    context = initialize()

    try:
        transactions = get_transactions(context)

        print(
            f"GET TRANSACTION DATA - Notícias encontradas: {len(transactions)}"
        )

        results = []

        for index, transaction in enumerate(transactions, start=1):
            try:
                print(
                    f"PROCESS TRANSACTION - {index}/{len(transactions)} - "
                    f"{transaction.get('title', '')[:80]}"
                )

                result = process_transaction(
                    transaction,
                    context,
                    index,
                )

                if result:
                    results.append(result)

            except Exception as exc:
                print(
                    f"Erro ao processar transação {index}: {exc}"
                )

        finish(
            results,
            context,
        )

    finally:
        context["browser"].close()
        context["playwright"].stop()

        print(
            "END PROCESS - Browser fechado"
        )


if __name__ == "__main__":
    main()