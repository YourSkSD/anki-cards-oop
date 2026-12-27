from pathlib import Path

import pytest

from anki.loader import TextFileLoader


@pytest.fixture()
def tmp_file(tmp_path):
    """Создаёт временный файл с одной парой слов и возвращает путь к нему."""
    path = tmp_path / "test_words.txt"
    path.write_text("hello,привет\n", encoding="utf-8")
    return str(path)


@pytest.fixture()
def empty_tmp_file(tmp_path):
    """Создаёт пустой временный файл и возвращает путь к нему."""
    path = tmp_path / "empty_words.txt"
    path.write_text("", encoding="utf-8")
    return str(path)


def test_load_words_loads_words_from_comma_separated_values(tmp_file):
    """Метод `load_words` класса `TextFileLoader` должен выполнить
    загрузку слов из файла, путь до которого передан
    при инициализации экземпляра класса `TextFileLoader`.
    """
    loader = TextFileLoader(file_path=tmp_file)
    words = loader.load_words()
    assert words == {"hello": "привет"}


def test_save_words_saves_words_as_comma_separated_values(empty_tmp_file):
    """Метод `save_words` должен сохранять слова в файл в формате
    «слово,перевод» — по одной паре на строку.
    """
    loader = TextFileLoader(file_path=empty_tmp_file)
    words = {"hello": "привет", "world": "мир"}
    loader.save_words(words)

    content = Path(empty_tmp_file).read_text(encoding="utf-8")
    expected_lines = {"hello,привет\n", "world,мир\n"}
    actual_lines = set(content.splitlines(keepends=True))
    assert (
        actual_lines == expected_lines
    ), "Файл должен содержать пары «слово,перевод» по одной на строку"


def test_load_words_returns_empty_dict_if_file_missing(tmp_path):
    """`load_words` возвращает пустой словарь, если файла не существует."""
    loader = TextFileLoader(file_path=tmp_path / "missing.txt")
    assert loader.load_words() == {}
