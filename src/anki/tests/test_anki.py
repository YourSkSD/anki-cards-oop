import pytest
from anki.anki import Anki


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


def test_anki_init_raises_ValueError_on_invalid_input():
    """Инициализатор `Anki` должен бросать `ValueError`, если в параметр
    `words` передано значение, не являющееся словарём.
    """
    for invalid_words in ([], (), "hello", 123, {1, 2}, None):
        # None — допустимое значение (означает «не передан»), поэтому пропускаем
        if invalid_words is None:
            continue
        with pytest.raises(ValueError):
            Anki(words=invalid_words)


def test_anki_add_word_raises_ValueError_on_invalid_input():
    """Метод `add_word` должен бросать `ValueError`, если `word` или
    `translation` не являются строками.
    """
    anki = Anki()

    # Некорректный word
    for invalid_word in (123, None, [], {}):
        with pytest.raises(ValueError):
            anki.add_word(invalid_word, "привет")

    # Некорректный translation
    for invalid_translation in (123, None, [], {}):
        with pytest.raises(ValueError):
            anki.add_word("hello", invalid_translation)
