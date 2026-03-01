"""Tests for utils.py"""
from utils import number_to_words, number_to_words_natural, number_to_words_digit_by_digit

def test_digit_by_digit():
    """Test phone number pronunciation."""
    assert number_to_words_digit_by_digit("995") == "девять девять пять"
    assert number_to_words_digit_by_digit("123") == "один два три"
    assert number_to_words_digit_by_digit("0") == "ноль"
    print("✅ Digit-by-digit tests passed")


def test_natural_numbers():
    """Test natural number pronunciation."""
    assert number_to_words_natural(0) == "ноль"
    assert number_to_words_natural(5) == "пять"
    assert number_to_words_natural(10) == "десять"
    assert number_to_words_natural(15) == "пятнадцать"
    assert number_to_words_natural(25) == "двадцать пять"
    assert number_to_words_natural(100) == "сто"
    assert number_to_words_natural(250) == "двести пятьдесят"
    assert number_to_words_natural(1000) == "один тысяча"
    print("✅ Natural numbers tests passed")


def test_full_conversion():
    """Test full text conversion."""
    
    # Phone number
    result = number_to_words("+995 595 209 885")
    print(f"Phone: {result}")
    assert "девять девять пять" in result
    assert "пять девять пять" in result
    
    # Price
    result = number_to_words("25 лари")
    print(f"Price: {result}")
    assert "двадцать пять лари" in result
    
    # Mixed
    result = number_to_words("Наш телефон +995 595 209 885, цена от 25 лари")
    print(f"Mixed: {result}")
    assert "девять девять пять" in result
    assert "двадцать пять лари" in result
    
    # No numbers
    result = number_to_words("Здравствуйте!")
    print(f"No numbers: {result}")
    assert result == "Здравствуйте!"
    
    print("✅ Full conversion tests passed")


if __name__ == "__main__":
    test_digit_by_digit()
    test_natural_numbers()
    test_full_conversion()
    print("\n🎉 All tests passed!")
