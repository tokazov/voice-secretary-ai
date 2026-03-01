"""
Утилиты для voice secretary
"""

import re
from typing import Dict


# Словари для преобразования чисел в слова
NUMBERS_RU = {
    0: "ноль", 1: "один", 2: "два", 3: "три", 4: "четыре",
    5: "пять", 6: "шесть", 7: "семь", 8: "восемь", 9: "девять",
    10: "десять", 11: "одиннадцать", 12: "двенадцать", 13: "тринадцать",
    14: "четырнадцать", 15: "пятнадцать", 16: "шестнадцать",
    17: "семнадцать", 18: "восемнадцать", 19: "девятнадцать",
    20: "двадцать", 30: "тридцать", 40: "сорок", 50: "пятьдесят",
    60: "шестьдесят", 70: "семьдесят", 80: "восемьдесят", 90: "девяносто",
    100: "сто", 200: "двести", 300: "триста", 400: "четыреста",
    500: "пятьсот", 600: "шестьсот", 700: "семьсот", 800: "восемьсот", 900: "девятьсот"
}

NUMBERS_EN = {
    0: "zero", 1: "one", 2: "two", 3: "three", 4: "four",
    5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine",
    10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen",
    14: "fourteen", 15: "fifteen", 16: "sixteen", 17: "seventeen",
    18: "eighteen", 19: "nineteen", 20: "twenty", 30: "thirty",
    40: "forty", 50: "fifty", 60: "sixty", 70: "seventy",
    80: "eighty", 90: "ninety"
}


def number_to_words_ru(num: int) -> str:
    """
    Преобразует число в русские слова.
    25 → "двадцать пять"
    """
    if num == 0:
        return NUMBERS_RU[0]
    
    if num < 0:
        return "минус " + number_to_words_ru(-num)
    
    if num in NUMBERS_RU:
        return NUMBERS_RU[num]
    
    if num < 100:
        tens = (num // 10) * 10
        ones = num % 10
        return f"{NUMBERS_RU[tens]} {NUMBERS_RU[ones]}"
    
    if num < 1000:
        hundreds = (num // 100) * 100
        remainder = num % 100
        if remainder == 0:
            return NUMBERS_RU[hundreds]
        return f"{NUMBERS_RU[hundreds]} {number_to_words_ru(remainder)}"
    
    if num < 1000000:
        thousands = num // 1000
        remainder = num % 1000
        
        # Склонение слова "тысяча"
        if thousands == 1:
            thousand_word = "тысяча"
        elif thousands < 5:
            thousand_word = "тысячи"
        else:
            thousand_word = "тысяч"
        
        result = f"{number_to_words_ru(thousands)} {thousand_word}"
        if remainder > 0:
            result += f" {number_to_words_ru(remainder)}"
        return result
    
    # Для больших чисел просто произносим по цифрам
    return " ".join(NUMBERS_RU[int(d)] for d in str(num))


def number_to_words_en(num: int) -> str:
    """
    Преобразует число в английские слова.
    25 → "twenty five"
    """
    if num == 0:
        return NUMBERS_EN[0]
    
    if num < 0:
        return "minus " + number_to_words_en(-num)
    
    if num in NUMBERS_EN:
        return NUMBERS_EN[num]
    
    if num < 100:
        tens = (num // 10) * 10
        ones = num % 10
        return f"{NUMBERS_EN[tens]} {NUMBERS_EN[ones]}"
    
    if num < 1000:
        hundreds = num // 100
        remainder = num % 100
        result = f"{NUMBERS_EN[hundreds]} hundred"
        if remainder > 0:
            result += f" {number_to_words_en(remainder)}"
        return result
    
    if num < 1000000:
        thousands = num // 1000
        remainder = num % 1000
        result = f"{number_to_words_en(thousands)} thousand"
        if remainder > 0:
            result += f" {number_to_words_en(remainder)}"
        return result
    
    # Для больших чисел произносим по цифрам
    return " ".join(NUMBERS_EN[int(d)] for d in str(num))


def digits_to_words(text: str, lang: str = "ru") -> str:
    """
    Преобразует длинные цифровые последовательности в произношение по цифрам.
    "595209885" → "пять девять пять два ноль девять восемь восемь пять"
    """
    digit_map = NUMBERS_RU if lang == "ru" else NUMBERS_EN
    return " ".join(digit_map[int(d)] for d in text)


def number_to_words(text: str, lang: str = "ru") -> str:
    """
    Главная функция: преобразует числа в тексте в слова.
    
    Правила:
    - Короткие числа (1-3 цифры) → слова ("25" → "двадцать пять")
    - Длинные последовательности (4+ цифры) → по цифрам ("595209885" → "пять девять пять...")
    - Числа с разделителями остаются как есть
    
    Args:
        text: исходный текст
        lang: язык ("ru" или "en")
    
    Returns:
        текст с числами, преобразованными в слова
    """
    
    # Функция для замены одного числа
    def replace_number(match):
        num_str = match.group(0)
        
        # Если число длиннее 6 цифр или содержит ведущие нули → произносим по цифрам
        if len(num_str) > 6 or (len(num_str) > 1 and num_str[0] == '0'):
            return digits_to_words(num_str, lang)
        
        # Иначе преобразуем как число
        num = int(num_str)
        if lang == "ru":
            return number_to_words_ru(num)
        else:
            return number_to_words_en(num)
    
    # Находим все последовательности цифр
    result = re.sub(r'\b\d+\b', replace_number, text)
    return result


# Примеры использования
if __name__ == "__main__":
    print("=== Тесты number_to_words ===")
    
    test_cases = [
        "У нас 25 специалистов",
        "Телефон: 595209885",
        "Цена: 1500 рублей",
        "Код подтверждения: 042",
        "Скидка 10 процентов на услугу номер 3",
    ]
    
    for text in test_cases:
        print(f"\nИсходный:    {text}")
        print(f"Преобразован: {number_to_words(text, 'ru')}")
