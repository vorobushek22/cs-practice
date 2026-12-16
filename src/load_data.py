# загрузка csv файла

import csv

CSV_PATH = "data/source.csv"


def load_csv(path=CSV_PATH):
    # читаем файл и возвращаем список словарей
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # если в строке меньше полей, чем в заголовке, пропускаем
            if None in row:
                continue
            # пропускаем строки с пустыми ячейками
            empty = False
            for v in row.values():
                if v is None or str(v).strip() == "":
                    empty = True
                    break
            if empty:
                continue
            rows.append(row)
    return rows


if __name__ == "__main__":
    data = load_csv()
    print("Загружено строк:", len(data))