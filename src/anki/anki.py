from copy import deepcopy
from random import choice


class Anki:
    """Коллекция слов и их переводов."""

    def __init__(self, *, words=None):
        """Инициализирует коллекцию слов.

        Args:
            words (dict[str, str] | None): Словарь начальных пар.
                Если не передан — коллекция пустая.

        Raises:
            ValueError: Если ``words`` не словарь или содержит
                нестроковые ключи/значения.
        """
        self._words = {}
        if words is not None:
            self._words = self._normalize_dict(words)

    @staticmethod
    def normalize_word(word):
        """Нормализует слово: убирает пробелы по краям и приводит к нижнему регистру.

        Args:
            word (str): Исходное слово.

        Returns:
            str: Нормализованное слово.

        Raises:
            ValueError: Если ``word`` не строка.
        """
        if not isinstance(word, str):
            raise ValueError(
                f"Параметр 'word' должен быть строкой, "
                f"получено: {type(word).__name__}"
            )
        return word.strip().lower()

    @staticmethod
    def _normalize_dict(words):
        """Валидирует и нормализует словарь слов.

        Args:
            words (dict[str, str]): Словарь вида ``{"слово": "перевод"}``.

        Returns:
            dict[str, str]: Новый словарь с нормализованными ключами и значениями.

        Raises:
            ValueError: Если ``words`` не словарь или содержит
                нестроковые ключи/значения.
        """
        if not isinstance(words, dict):
            raise ValueError(
                f"Параметр 'words' должен быть словарём (dict), "
                f"получено: {type(words).__name__}"
            )

        normalized = {}
        for key, value in words.items():
            if not isinstance(key, str):
                raise ValueError(
                    f"Все ключи словаря 'words' должны быть строками, "
                    f"получен ключ типа {type(key).__name__}: {key!r}"
                )
            if not isinstance(value, str):
                raise ValueError(
                    f"Все значения словаря 'words' должны быть строками, "
                    f"получено значение типа {type(value).__name__}: {value!r}"
                )
            normalized[Anki.normalize_word(key)] = Anki.normalize_word(value)

        return normalized

    @property
    def words(self):
        """Копия словаря слов и переводов.

        Returns:
            dict[str, str]: Новый словарь вида ``{"слово": "перевод"}``.
        """
        return deepcopy(self._words)

    @words.setter
    def words(self, new_words):
        """Устанавливает новый словарь слов.

        Args:
            new_words (dict[str, str]): Словарь вида ``{"слово": "перевод"}``.
                Ключи и значения нормализуются.

        Raises:
            ValueError: Если ``new_words`` не словарь или содержит
                нестроковые ключи/значения.
        """
        self._words = self._normalize_dict(new_words)

    def add_word(self, word, translation):
        """Добавляет пару «слово → перевод» в коллекцию.

        Args:
            word (str): Слово для добавления.
            translation (str): Перевод слова.

        Raises:
            ValueError: Если ``word`` или ``translation`` не являются строками.
        """
        if not isinstance(word, str):
            raise ValueError(
                f"Параметр 'word' должен быть строкой, "
                f"получено: {type(word).__name__}"
            )
        if not isinstance(translation, str):
            raise ValueError(
                f"Параметр 'translation' должен быть строкой, "
                f"получено: {type(translation).__name__}"
            )
        self._words[self.normalize_word(word)] = self.normalize_word(translation)

    def get_random_word(self):
        """Возвращает перевод указанного слова.

        Args:
            word (str): Слово, перевод которого нужно получить.

        Returns:
            str: Перевод слова.

        Raises:
            ValueError: Если слово не найдено или ``word`` не строка.
        """
        if not self._words:
            raise ValueError("Коллекция слов пуста")
        return choice(list(self._words.keys()))

    def get_translation(self, word):
        """Возвращает перевод указанного слова.

        Args:
            word (str): Слово, перевод которого нужно получить.

        Returns:
            str: Перевод слова из коллекции.

        Raises:
            ValueError: Если слово отсутствует в коллекции или ``word`` не строка.
        """
        if not isinstance(word, str):
            raise ValueError(
                f"Параметр 'word' должен быть строкой, "
                f"получено: {type(word).__name__}"
            )
        normalized = self.normalize_word(word)
        if normalized not in self._words:
            raise ValueError(f"Слово {word!r} отсутствует в коллекции")
        return self._words[normalized]

    def check_translation(self, word, translation):
        """Проверяет корректность перевода слова.

        Args:
            word (str): Слово для проверки.
            translation (str): Предполагаемый перевод.

        Returns:
            bool: ``True``, если перевод верен, иначе ``False``.

        Raises:
            ValueError: Если ``word`` отсутствует или аргументы не строки.
        """
        if not isinstance(word, str):
            raise ValueError(
                f"Параметр 'word' должен быть строкой, "
                f"получено: {type(word).__name__}"
            )
        if not isinstance(translation, str):
            raise ValueError(
                f"Параметр 'translation' должен быть строкой, "
                f"получено: {type(translation).__name__}"
            )
        normalized_word = self.normalize_word(word)
        if normalized_word not in self._words:
            raise ValueError(f"Слово {word!r} отсутствует в коллекции")
        return self._words[normalized_word] == self.normalize_word(translation)

    def __contains__(self, word):
        """Проверяет наличие слова в коллекции."""
        if not isinstance(word, str):
            raise ValueError(
                f"Параметр 'word' должен быть строкой, "
                f"получено: {type(word).__name__}"
            )
        return self.normalize_word(word) in self._words

    def __iter__(self):
        """Итерирует по парам (слово, перевод)."""
        return iter(self._words.items())

    def __len__(self):
        """Возвращает количество слов в коллекции."""
        return len(self._words)

    def __str__(self):
        """Текстовое представление коллекции."""
        return f"Колода карт Anki, total_words: {len(self._words)}"
