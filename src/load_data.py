import csv

CSV_PATH = "data/source2.csv"   

# соответствие длинных заголовков и коротких имен
COLUMNS = {
    "Your Age": "age",
    "What is your weight": "weight",
    "Your Height": "height",
    "What is your gender?": "gender",
    "What is your occupation?": "employment",
    "What time do you usually go to bed?": "bedtime",
    "How long does it take you to fall asleep after going to bed?": "fall_asleep",
    "How many hours of sleep do you get on average per night?": "sleep_hours_text",
    "Do you have difficulty falling asleep?": "difficulty_asleep",
    "How often do you find it hard to concentrate due to lack of sleep?": "concentration",
    "How would you rate the comfort of your sleeping environment": "comfort",
}


def load_csv(path=CSV_PATH):
    # читаем файл и возвращаем список словарей с короткими ключами
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # если строка неполная - пропускаем
            if None in row:
                continue

            new_row = {}
            empty = False
            for long_name, short_name in COLUMNS.items():
                value = row.get(long_name)
                if value is None or str(value).strip() == "":
                    empty = True
                    break
                new_row[short_name] = str(value).strip()

            if empty:
                continue
            rows.append(new_row)
    return rows