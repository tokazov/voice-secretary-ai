"""Demo script to test number_to_words conversion."""
from utils import number_to_words

# Test cases
test_cases = [
    "Здравствуйте! Наш телефон +995 595 209 885",
    "Цена от 25 лари",
    "Стоимость 100 лари за месяц",
    "Мы работаем с 10 до 19 часов",
    "Позвоните по номеру +7 495 123 45 67",
    "Скидка 15 процентов",
    "Доставка 5 лари",
    "График: понедельник-пятница 9:00-18:00",
    "Первый взнос 1000 лари, затем по 50 лари в месяц",
]

print("=" * 80)
print("🎙️ AI Voice Secretary — Number-to-Words Demo")
print("=" * 80)
print()

for i, text in enumerate(test_cases, 1):
    converted = number_to_words(text, lang="ru")
    
    print(f"{i}. ОРИГИНАЛ:")
    print(f"   {text}")
    print()
    print(f"   ПРОИЗНЕСЁТ:")
    print(f"   {converted}")
    print()
    print("-" * 80)
    print()

print("✅ Все тесты выполнены!")
print()
print("📝 Примечания:")
print("   • Телефонные номера произносятся по цифрам с паузами (запятыми)")
print("   • Обычные числа произносятся словами (двадцать пять, сто)")
print("   • Большие числа (>1000) тоже произносятся по цифрам для надёжности")
