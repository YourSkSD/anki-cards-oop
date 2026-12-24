import pytest
from pathlib import Path

from anki.anki import Anki
from anki.loader import TextFileLoader


@pytest.fixture()
def words_file(tmp_path):
    """Временный файл с исходными словами."""
    path = tmp_path / "words.txt"
    path.write_text("hello,привет\nworld,мир\n", encoding="utf-8")
    return path


def test_integration(words_file):
    """Полный сценарий: загрузка → Anki → проверка → добавление → сохранение."""
    # 1. Создайте TextFileLoader с временным файлом.
    loader = TextFileLoader(file_path=words_file)

    # 2. Загрузите слова методом load_words().
    loaded = loader.load_words()
    assert loaded == {"hello": "привет", "world": "мир"}

    # 3. Создайте Anki с загруженными словами.
    anki = Anki(words=loaded)

    # 4. Проверьте, что get_words() возвращает правильные слова.
    assert anki.get_words() == {"hello": "привет", "world": "мир"}

    # 5. Добавьте новое слово через add_word().
    anki.add_word("  PyThOn  ", " ПИТОН ")
    assert anki.get_words() == {
        "hello": "привет",
        "world": "мир",
        "python": "питон",
    }

    # 6. Сохраните слова через save_words().
    loader.save_words(anki.get_words())

    # 7. Проверьте, что файл содержит все слова (исходные и новое).
    content = Path(words_file).read_text(encoding="utf-8")
    lines = set(content.splitlines(keepends=True))
    assert lines == {
        "hello,привет\n",
        "world,мир\n",
        "python,питон\n",
    }
