"""Сверка двух учебных CSV. Все акты вымышлены, суммы указаны в целых рублях."""

import csv
import sys
from collections import defaultdict


def read_rows(filename):
    rows = defaultdict(list)
    with open(filename, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        try:
            columns = reader.fieldnames or []
            for column in ("Акт", "Документ", "Сумма, ₽"):
                if column not in columns:
                    raise ValueError(f"{filename}: нет столбца «{column}»")
                if columns.count(column) > 1:
                    raise ValueError(f"{filename}: повтор столбца «{column}»")

            for row in reader:
                act = (row["Акт"] or "").strip()
                document = (row["Документ"] or "").strip()
                amount = (row["Сумма, ₽"] or "").strip()
                digits = amount[1:] if amount.startswith(("+", "-")) else amount
                if (
                    None in row or None in row.values() or not act or not document
                    or not digits.isascii() or not digits.isdecimal()
                ):
                    raise ValueError(
                        f"{filename}, строка {reader.line_num}: "
                        "нужны номер акта, номер документа и сумма в целых рублях"
                    )
                rows[act, document].append((reader.line_num, int(amount)))
        except csv.Error as error:
            raise ValueError(f"{filename}, строка {reader.line_num}: неверный CSV") from error
    if not rows:
        raise ValueError(f'{filename}: нет строк данных')
    return rows


def main():
    ours = read_rows("ours.csv")
    theirs = read_rows("theirs.csv")
    our_acts = {act for act, document in ours}
    their_acts = {act for act, document in theirs}
    print(f"Учебные данные. Актов всего: {len(our_acts | their_acts)}")
    for act in sorted(our_acts - their_acts):
        print(f"Только у нас целый акт: {act}")
    for act in sorted(their_acts - our_acts):
        print(f"Только у них целый акт: {act}")

    pairs = matches = pair_delta = 0
    for act, document in sorted(ours.keys() | theirs.keys()):
        left = ours.get((act, document), [])
        right = theirs.get((act, document), [])
        label = f"{act} / {document}"
        if len(left) != 1 or len(right) != 1:
            for side, rows in (("у нас", left), ("у них", right)):
                if not rows:
                    print(f"Пропуск {side}: {label}")
                elif len(rows) > 1:
                    lines = ", ".join(str(line) for line, amount in rows)
                    print(f"Повтор {side}: {label}, строки {lines}")
            continue

        pairs += 1
        our_line, our_amount = left[0]
        their_line, their_amount = right[0]
        delta = our_amount - their_amount
        pair_delta += delta
        if delta:
            print(
                f"Расхождение: {label}, у нас {our_amount} ₽ (строка {our_line}), "
                f"у них {their_amount} ₽ (строка {their_line}), разница {delta:+d} ₽"
            )
        else:
            matches += 1

    for side, export in (("У нас", ours), ("У них", theirs)):
        count = sum(len(rows) for rows in export.values())
        total = sum(amount for rows in export.values() for line, amount in rows)
        print(f"{side}: строк {count}, в парах {pairs}, вне пар {count - pairs}, итог {total} ₽")
    print(f"Пар: {pairs}, совпали: {matches}, расхождений: {pairs - matches}")
    print(f"Сумма разниц по парам (наша − их): {pair_delta} ₽")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"Ошибка: {error}")
