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


def mean_by_category(data, category_key, value_key):
    # среднее значение по каждой категории
    groups = {}
    for row in data:
        cat = row.get(category_key)
        v = to_float(row, value_key)
        if cat is None or v is None:
            continue
        if cat not in groups:
            groups[cat] = []
        groups[cat].append(v)

    result = {}
    for cat in groups:
        vals = groups[cat]
        result[cat] = sum(vals) / len(vals)
    return result


def top_category(data, category_key, value_key):
    # категория с самым большим средним значением
    means = mean_by_category(data, category_key, value_key)
    if not means:
        return None, 0.0

    best_cat = None
    best_val = None
    for cat in means:
        if best_val is None or means[cat] > best_val:
            best_cat = cat
            best_val = means[cat]
    return best_cat, best_val


if __name__ == "__main__":
    data = load_csv()

    print("Строк в файле:", count_rows(data))
    print("Средний сон:", round(mean_value(data, "sleep_hours"), 2), "ч")

    top_occ, top_quality = top_category(data, "occupation", "sleep_quality")
    print("Профессия с самым высоким средним качеством сна:", top_occ)
    print("Среднее качество сна у неё:", round(top_quality, 2))