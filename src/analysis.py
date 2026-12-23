import numpy as np
import matplotlib.pyplot as plt
from load_data import load_csv

AGE_GROUPS = ["Under 18", "18-30", "31-50", "Above 50"]


# ---------- перевод текстовых ответов в числа ----------

def parse_sleep(text):
    # перевод вариантов продолжительности сна в часы
    if text == "Less than 4 hours":
        return 3.0
    if text == "4-6 hours":
        return 5.0
    if text == "6-8 hours":
        return 7.0
    if text == "More than 8 hours":
        return 9.0
    return None


def to_float(text):
    # перевод строки в число, если не получилось - None
    try:
        return float(text)
    except (ValueError, TypeError):
        return None


def sleep_hours_func(row):
    return parse_sleep(row["sleep_hours_text"])


def comfort_func(row):
    return to_float(row["comfort"])


# ---------- базовые подсчёты ----------

def count_rows(data):
    # сколько строк прочитано
    return len(data)


def mean_sleep(data):
    # средняя продолжительность сна
    values = []
    for row in data:
        v = parse_sleep(row["sleep_hours_text"])
        if v is not None:
            values.append(v)
    if not values:
        return 0.0
    return sum(values) / len(values)


def mean_comfort(data):
    # средняя оценка комфорта сна
    values = []
    for row in data:
        v = to_float(row["comfort"])
        if v is not None:
            values.append(v)
    if not values:
        return 0.0
    return sum(values) / len(values)


# ---------- группировки ----------

def mean_by_category(data, category_key, value_func):
    # среднее значение по каждой категории
    groups = {}
    for row in data:
        cat = row.get(category_key)
        val = value_func(row)
        if cat is None or val is None:
            continue
        if cat not in groups:
            groups[cat] = []
        groups[cat].append(val)

    result = {}
    for cat in groups:
        vals = groups[cat]
        result[cat] = sum(vals) / len(vals)
    return result


def top_category(data, category_key, value_func):
    # категория с самым большим средним значением
    means = mean_by_category(data, category_key, value_func)
    if not means:
        return None, 0.0

    best_cat = None
    best_val = None
    for cat in means:
        if best_val is None or means[cat] > best_val:
            best_cat = cat
            best_val = means[cat]
    return best_cat, best_val


def mean_sleep_by_age(data):
    # средний сон по возрастным группам в заданном порядке
    groups = {}
    for row in data:
        age = row.get("age")
        val = parse_sleep(row["sleep_hours_text"])
        if age is None or val is None:
            continue
        if age not in groups:
            groups[age] = []
        groups[age].append(val)

    result = {}
    for g in AGE_GROUPS:
        if g in groups:
            vals = groups[g]
            result[g] = sum(vals) / len(vals)
    return result


def mean_by_gender(data, value_func):
    # сравнение двух групп: мужчины и женщины
    groups = {"Male": [], "Female": []}
    for row in data:
        gender = row.get("gender")
        val = value_func(row)
        if gender in groups and val is not None:
            groups[gender].append(val)

    result = {}
    for g in groups:
        if groups[g]:
            result[g] = sum(groups[g]) / len(groups[g])
    return result


# ---------- новая метрика: дефицит сна ----------

def mean_sleep_deficit(data, target=8.0):
    # средний дефицит сна: сколько в среднем не хватает до 8 часов
    values = []
    for row in data:
        hours = parse_sleep(row["sleep_hours_text"])
        if hours is None:
            continue
        if hours < target:
            deficit = target - hours
        else:
            deficit = 0.0
        values.append(deficit)

    if not values:
        return 0.0
    return sum(values) / len(values)


# ---------- запись ответов в файл ----------

def write_answers(path, lines):
    with open(path, "w", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")


# ---------- NumPy ----------

def numpy_analysis(data):
    # берем часы сна и делаем массив numpy
    sleep_values = []
    for row in data:
        v = parse_sleep(row["sleep_hours_text"])
        if v is not None:
            sleep_values.append(v)

    values = np.array(sleep_values)
    print("NumPy массив часов сна:")
    print("  форма:", values.shape)
    print("  среднее:", round(values.mean(), 2))
    print("  максимум:", values.max())

    # сколько значений выше среднего (маска)
    above_average = values[values > values.mean()]
    print("  значений выше среднего:", len(above_average))

    # таблица из двух столбцов: часы сна и комфорт
    pairs = []
    for row in data:
        h = parse_sleep(row["sleep_hours_text"])
        c = to_float(row["comfort"])
        if h is not None and c is not None:
            pairs.append([h, c])

    table = np.array(pairs)
    print("NumPy таблица (sleep_hours, comfort):")
    print("  форма:", table.shape)
    print("  первые 3 строки и 2 столбца:")
    print(table[:3, :2])


# ---------- графики Matplotlib ----------

def plot_sleep_by_age(data, path="charts/sleep_by_age.png"):
    # линия среднего сна по возрастным группам
    age_sleep = mean_sleep_by_age(data)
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


def plot_comfort_by_employment(data, path="charts/comfort_by_employment.png"):
    # столбцы: средний комфорт сна по группам занятости
    means = mean_by_category(data, "employment", comfort_func)

    cats = sorted(means.keys(), key=lambda c: means[c])
    values = [means[c] for c in cats]

    fig, ax = plt.subplots()
    ax.bar(cats, values)
    ax.set_ylim(bottom=0)
    ax.set_title("Средний комфорт сна по группам занятости")
    ax.set_xlabel("Группа занятости")
    ax.set_ylabel("Средний комфорт (1–5)")
    plt.xticks(rotation=30, ha="right")
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_sleep_histogram(data, path="charts/sleep_hist.png"):
    # гистограмма распределения часов сна
    sleep_values = []
    for row in data:
        v = parse_sleep(row["sleep_hours_text"])
        if v is not None:
            sleep_values.append(v)

    fig, ax = plt.subplots()
    ax.hist(sleep_values, bins=8)
    ax.set_title("Распределение часов сна")
    ax.set_xlabel("Часы сна")
    ax.set_ylabel("Число ответов")
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_sleep_vs_comfort(data, path="charts/sleep_vs_comfort.png"):
    # считаем, сколько раз встретилась каждая пара (сон, комфорт)
    counts = {}
    for row in data:
        h = parse_sleep(row["sleep_hours_text"])
        c = to_float(row["comfort"])
        if h is None or c is None:
            continue
        key = (h, c)
        counts[key] = counts.get(key, 0) + 1

    xs = []
    ys = []
    sizes = []
    for key in counts:
        xs.append(key[0])
        ys.append(key[1])
        # размер кружка зависит от числа ответов
        sizes.append(10 + counts[key] * 1.5)

    fig, ax = plt.subplots()
    ax.scatter(xs, ys, s=sizes, alpha=0.6, edgecolors="black")
    ax.set_xticks([3, 5, 7, 9])
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_title("Сон и комфорт спального места")
    ax.set_xlabel("Часы сна")
    ax.set_ylabel("Комфорт (1–5)")
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    data = load_csv()

    lines = []

    lines.append("Строк в файле: " + str(count_rows(data)))
    lines.append("Средний сон: " + str(round(mean_sleep(data), 2)) + " ч")
    lines.append("Средний комфорт сна: " + str(round(mean_comfort(data), 2)))

    top_group, top_val = top_category(data, "employment", comfort_func)
    lines.append(
        "Группа занятости с самым высоким средним комфортом сна: "
        + str(top_group)
        + " ("
        + str(round(top_val, 2))
        + ")"
    )

    lines.append("Средний сон по возрастным группам:")
    age_sleep = mean_sleep_by_age(data)
    for g in AGE_GROUPS:
        if g in age_sleep:
            lines.append("  " + g + ": " + str(round(age_sleep[g], 2)) + " ч")

    gender_sleep = mean_by_gender(data, sleep_hours_func)
    gender_comfort = mean_by_gender(data, comfort_func)
    if "Male" in gender_sleep:
        lines.append(
            "Мужчины: средний сон "
            + str(round(gender_sleep["Male"], 2))
            + " ч, средний комфорт "
            + str(round(gender_comfort.get("Male", 0), 2))
        )
    if "Female" in gender_sleep:
        lines.append(
            "Женщины: средний сон "
            + str(round(gender_sleep["Female"], 2))
            + " ч, средний комфорт "
            + str(round(gender_comfort.get("Female", 0), 2))
        )

    lines.append("Средний дефицит сна: " + str(round(mean_sleep_deficit(data), 2)) + " ч")

    for line in lines:
        print(line)

    write_answers("results/answers.txt", lines)

    numpy_analysis(data)

    plot_sleep_by_age(data)
    plot_comfort_by_employment(data)
    plot_sleep_histogram(data)
    plot_sleep_vs_comfort(data)