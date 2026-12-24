import pytest  # Не забудьте добавить импорт библиотеки.
from anki import Anki


@pytest.mark.parametrize(
    "word, case, expected",
    [
        ("hello", "корректных данных", "hello"),
        (
            "hello world",
            "отсутствия пробельных символов в начале или конце строки",
            "hello world",
        ),
        ("python", "корректных данных", "python"),
    ],
)
def test_normalize_word_method_returns_valid_input_unchanged(word, case, expected):
    """Метод `normalize_word` класса `Anki` должен вернуть переданную строку
    неизменённой, если:
     - строка записана в нижнем регистре,
     - в начале и в конце строки нет пробелов.
    """
    assert Anki.normalize_word(word) == expected, (
        "Метод `normalize_word` должен возвращать неизменённую строку," f" если {case}"
    )


@pytest.mark.parametrize(
    "invalid_input",
    [
        1,
        [],
        set(),
    ],
)
def test_normalize_word_raises_ValueError_on_invalid_input(invalid_input):
    """Метод `normalize_word` класса `Anki` должен выдавать исключение
    `ValueError`, если в качестве значения параметра `word`
    передана не строка.
    """
    with pytest.raises(ValueError, match="должно быть строкой"):
        Anki.normalize_word(invalid_input)
        pytest.fail(
            "Метод `normalize_word` должен выдавать ValueError"
            " для нестроковых параметров"
        )
