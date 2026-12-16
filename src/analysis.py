from load_data import load_csv


def to_float(row, key):
    # переводим значение ячейки в float, если не получилось - None
    try:
        return float(row[key])
    except (KeyError, ValueError, TypeError):
        return None


def count_rows(data):
    # сколько строк прочитано
    return len(data)


def mean_value(data, key):
    # среднее значение по столбцу
    values = []
    for row in data:
        v = to_float(row, key)
        if v is not None:
            values.append(v)
    if not values:
        return 0.0
    return sum(values) / len(values)


if __name__ == "__main__":
    data = load_csv()
    print("Строк в файле:", count_rows(data))
    print("Средний сон:", round(mean_value(data, "sleep_hours"), 2), "ч")