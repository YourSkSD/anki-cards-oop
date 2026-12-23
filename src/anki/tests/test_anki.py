import pytest
from anki import Anki


def test_everything_works_ok():
    """Проверяет, что наш способ организации тестов работает."""
    assert True, "Что-то пошло не так"


def test_normalize_word_method_returns_valid_input_unchanged():
    """Метод `normalize_word` класса `Anki` должен вернуть переданную строку
    неизменённой, если:
     - строка записана в нижнем регистре,
     - в начале и в конце строки нет пробелов.
    """
    assert Anki.normalize_word("hello") == "hello", (
        "Метод `normalize_word` должен возвращать неизменённую строку,"
        " если данные корректны"
    )
    assert Anki.normalize_word("hello world") == "hello world", (
        "Метод `normalize_word` должен возвращать неизменённую строку,"
        " если в начале и в конце строки нет пробелов"
    )


def test_normalize_word_strips_and_lowercases():
    """normalize_word убирает пробелы по краям и приводит к нижнему регистру."""
    assert Anki.normalize_word("  HELLO  ") == "hello"


def test_normalize_word_rejects_non_string():
    """normalize_word бросает ValueError на нестроке."""
    with pytest.raises(ValueError):
        Anki.normalize_word(123)


def test_add_word_normalizes_both():
    """add_word нормализует слово и перевод."""
    anki = Anki()
    anki.add_word("  HELLO  ", " ПРИВЕТ ")
    assert anki.get_words() == {"hello": "привет"}


def test_get_words_returns_copy():
    """get_words возвращает копию — мутация не влияет на класс."""
    anki = Anki(words={"Hello": "Привет"})
    words = anki.get_words()
    words["hack"] = "взлом"
    assert "hack" not in anki.get_words()
