import numpy as np
import matplotlib.pyplot as plt
from load_data import load_csv

AGE_GROUPS = ["18-29", "30-39", "40-49", "50-59", "60+"]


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


def age_group(age):
    # определяем возрастную группу по возрасту
    if age < 30:
        return "18-29"
    if age < 40:
        return "30-39"
    if age < 50:
        return "40-49"
    if age < 60:
        return "50-59"
    return "60+"


def mean_by_age_group(data, value_key):
    # среднее значение по возрастным группам
    groups = {}
    for row in data:
        age = to_float(row, "age")
        v = to_float(row, value_key)
        if age is None or v is None:
            continue
        g = age_group(age)
        if g not in groups:
            groups[g] = []
        groups[g].append(v)

    result = {}
    for g in AGE_GROUPS:
        if g in groups:
            vals = groups[g]
            result[g] = sum(vals) / len(vals)
    return result


def mean_by_shift(data, value_key):
    # среднее значение отдельно для сменных и несменных работников
    # shift_work = 0 - без смен, 1 - со сменами
    groups = {0: [], 1: []}
    for row in data:
        try:
            shift = int(float(row["shift_work"]))
        except (KeyError, ValueError, TypeError):
            continue
        v = to_float(row, value_key)
        if v is None:
            continue
        if shift in groups:
            groups[shift].append(v)

    result = {}
    for shift in groups:
        if groups[shift]:
            vals = groups[shift]
            result[shift] = sum(vals) / len(vals)
    return result


def mean_sleep_deficit(data, target_hours=8.0):
    # средний дефицит сна: сколько в среднем не хватает до 8 часов
    values = []
    for row in data:
        hours = to_float(row, "sleep_hours")
        if hours is None:
            continue
        if hours < target_hours:
            deficit = target_hours - hours
        else:
            deficit = 0.0
        values.append(deficit)

    if not values:
        return 0.0
    return sum(values) / len(values)


def write_answers(path, lines):
    # записываем строки в файл
    with open(path, "w", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")


def numpy_analysis(data):
    # берем столбец sleep_hours и делаем из него массив numpy
    sleep_hours = []
    for row in data:
        v = to_float(row, "sleep_hours")
        if v is not None:
            sleep_hours.append(v)

    values = np.array(sleep_hours)
    print("NumPy массив sleep_hours:")
    print("  форма:", values.shape)
    print("  среднее:", round(values.mean(), 2))
    print("  максимум:", values.max())

    # сколько значений выше среднего (маска)
    above_average = values[values > values.mean()]
    print("  значений выше среднего:", len(above_average))

    # собираем таблицу из двух столбцов: sleep_hours и sleep_quality
    pairs = []
    for row in data:
        h = to_float(row, "sleep_hours")
        q = to_float(row, "sleep_quality")
        if h is not None and q is not None:
            pairs.append([h, q])

    table = np.array(pairs)
    print("NumPy таблица (sleep_hours, sleep_quality):")
    print("  форма:", table.shape)
    print("  первые 3 строки и 2 столбца:")
    print(table[:3, :2])


def plot_sleep_by_age_group(data, path="charts/sleep_by_age_group.png"):
    # строим линию среднего сна по возрастным группам
    age_sleep = mean_by_age_group(data, "sleep_hours")
    labels = []
    values = []
    for g in AGE_GROUPS:
        if g in age_sleep:
            labels.append(g)
            values.append(age_sleep[g])

    fig, ax = plt.subplots()
    ax.plot(labels, values, marker="o")
    ax.set_title("Средний сон по возрастным группам")
    ax.set_xlabel("Возрастная группа")
    ax.set_ylabel("Средний сон, ч")
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_quality_by_occupation(data, path="charts/quality_by_occupation.png"):
    # столбцы: среднее качество сна по профессиям
    means = mean_by_category(data, "occupation", "sleep_quality")

    # сортируем профессии по значению
    cats = sorted(means.keys(), key=lambda c: means[c])
    values = [means[c] for c in cats]

    fig, ax = plt.subplots()
    ax.bar(cats, values)
    ax.set_ylim(bottom=0)
    ax.set_title("Среднее качество сна по профессиям")
    ax.set_xlabel("Профессия")
    ax.set_ylabel("Среднее качество сна")
    plt.xticks(rotation=45, ha="right")
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_sleep_histogram(data, path="charts/sleep_hours_hist.png"):
    # гистограмма распределения часов сна
    sleep_hours = []
    for row in data:
        v = to_float(row, "sleep_hours")
        if v is not None:
            sleep_hours.append(v)

    fig, ax = plt.subplots()
    ax.hist(sleep_hours, bins=20)
    ax.set_title("Распределение часов сна")
    ax.set_xlabel("Часы сна")
    ax.set_ylabel("Число записей")
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_stress_vs_quality(data, path="charts/stress_vs_quality.png"):
    # точки: уровень стресса против качества сна
    xs = []
    ys = []
    for row in data:
        stress = to_float(row, "stress_level")
        quality = to_float(row, "sleep_quality")
        if stress is not None and quality is not None:
            xs.append(stress)
            ys.append(quality)

    fig, ax = plt.subplots()
    ax.scatter(xs, ys)
    ax.set_title("Стресс и качество сна")
    ax.set_xlabel("Уровень стресса")
    ax.set_ylabel("Качество сна")
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    data = load_csv()

    lines = []

    lines.append("Строк в файле: " + str(count_rows(data)))
    lines.append("Средний сон: " + str(round(mean_value(data, "sleep_hours"), 2)) + " ч")

    top_occ, top_quality = top_category(data, "occupation", "sleep_quality")
    lines.append(
        "Профессия с самым высоким средним качеством сна: "
        + str(top_occ)
        + " ("
        + str(round(top_quality, 2))
        + ")"
    )

    lines.append("Средний сон по возрастным группам:")
    age_sleep = mean_by_age_group(data, "sleep_hours")
    for g in AGE_GROUPS:
        if g in age_sleep:
            lines.append("  " + g + ": " + str(round(age_sleep[g], 2)) + " ч")

    shift_sleep = mean_by_shift(data, "sleep_hours")
    shift_stress = mean_by_shift(data, "stress_level")
    if 0 in shift_sleep:
        lines.append(
            "Без смен: средний сон "
            + str(round(shift_sleep[0], 2))
            + " ч, средний стресс "
            + str(round(shift_stress.get(0, 0), 2))
        )
    if 1 in shift_sleep:
        lines.append(
            "Со сменами: средний сон "
            + str(round(shift_sleep[1], 2))
            + " ч, средний стресс "
            + str(round(shift_stress.get(1, 0), 2))
        )

    lines.append("Средний дефицит сна: " + str(round(mean_sleep_deficit(data), 2)) + " ч")

    for line in lines:
        print(line)

    write_answers("results/answers.txt", lines)

    numpy_analysis(data)

    plot_sleep_by_age_group(data)
    plot_quality_by_occupation(data)
    plot_sleep_histogram(data)
    plot_stress_vs_quality(data)