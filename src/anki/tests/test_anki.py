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


def test_contains_normalizes_input():
    """`in` находит слово независимо от регистра и пробелов."""
    anki = Anki(words={"Python": "Питон"})
    assert "python" in anki
    assert "PYTHON" in anki
    assert "  python  " in anki
    assert "TypeScript" not in anki


def test_contains_rejects_non_string():
    """`in` с нестрокой бросает ValueError."""
    anki = Anki()
    with pytest.raises(ValueError):
        123 in anki


def test_str_reports_word_count():
    """`str(Anki)` содержит количество слов."""
    assert str(Anki()) == "Колода карт Anki, total_words: 0"
    assert str(Anki(words={"Python": "Питон"})) == "Колода карт Anki, total_words: 1"


def test_get_random_word_returns_word_from_collection():
    anki = Anki(words={"hello": "привет", "world": "мир"})
    assert anki.get_random_word() in {"hello", "world"}


def test_get_random_word_raises_on_empty_collection():
    with pytest.raises(ValueError):
        Anki().get_random_word()


def test_get_translation_returns_translation():
    anki = Anki(words={"hello": "привет"})
    assert anki.get_translation("HELLO") == "привет"


def test_get_translation_raises_on_missing_word():
    with pytest.raises(ValueError):
        Anki(words={"hello": "привет"}).get_translation("python")


def test_check_translation_returns_true_on_correct():
    anki = Anki(words={"hello": "привет"})
    assert anki.check_translation("  HELLO ", " ПРИВЕТ ") is True


def test_check_translation_returns_false_on_incorrect():
    anki = Anki(words={"hello": "привет"})
    assert anki.check_translation("hello", "пока") is False


def test_check_translation_raises_on_missing_word():
    with pytest.raises(ValueError):
        Anki(words={"hello": "привет"}).check_translation("python", "питон")
