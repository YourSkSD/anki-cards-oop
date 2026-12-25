from copy import deepcopy
from random import choice


class Anki:
    """Коллекция слов и их переводов.

    Хранит словарь «слово → перевод» во внутреннем атрибуте ``_words``.
    Отвечает за нормализацию слов и добавление новых пар.
    """

    def __init__(self, *, words=None):
        """Инициализирует коллекцию слов.

        Args:
            words (dict[str, str] | None): Словарь начальных пар
                «слово → перевод». Если не передан — коллекция пустая.

        Raises:
            ValueError: Если ``words`` не словарь или содержит
                нестроковые ключи/значения.
        """
        self._words = {}

        if words is None:
            return

        if not isinstance(words, dict):
            raise ValueError(
                f"Параметр 'words' должен быть словарём (dict), "
                f"получено: {type(words).__name__}"
            )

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
            self._words[self.normalize_word(key)] = self.normalize_word(value)

    @staticmethod
    def normalize_word(word):
        """Нормализует слово: убирает пробелы по краям и приводит к нижнему регистру.

        Args:
            word (str): Исходное слово для нормализации.

        Returns:
            str: Нормализованное слово.

        Raises:
            ValueError: Если ``word`` не является строкой.
        """
        if not isinstance(word, str):
            raise ValueError(
                f"Параметр 'word' должен быть строкой, "
                f"получено: {type(word).__name__}"
            )
        return word.strip().lower()

    def add_word(self, word, translation):
        """Добавляет пару «слово → перевод» в коллекцию.

        Оба значения нормализуются через :meth:`normalize_word`.

        Args:
            word (str): Слово для добавления.
            translation (str): Перевод слова.

        Returns:
            None: Метод ничего не возвращает.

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

    def get_words(self):
        """Возвращает копию словаря со словами и переводами.

        Returns:
            dict[str, str]: Копия словаря ``_words`` вида
                ``{"слово": "перевод"}``.
        """
        return deepcopy(self._words)

    def __iter__(self):
        """Возвращает итератор по парам «слово → перевод» коллекции.

        Yields:
            tuple[str, str]: Очередная пара (слово, перевод).
        """
        return iter(self._words.items())

    def __len__(self):
        """Возвращает количество слов в коллекции.

        Returns:
            int: Число пар «слово → перевод».
        """
        return len(self._words)

    def __contains__(self, word):
        """Проверяет наличие слова в коллекции.

        Искомое слово нормализуется через :meth:`normalize_word`.

        Args:
            word (str): Слово для проверки.

        Returns:
            bool: ``True``, если слово есть в коллекции, иначе ``False``.

        Raises:
            ValueError: Если ``word`` не является строкой.
        """
        if not isinstance(word, str):
            raise ValueError(
                f"Параметр 'word' должен быть строкой, "
                f"получено: {type(word).__name__}"
            )
        return self.normalize_word(word) in self._words

    def __str__(self):
        """Возвращает текстовое представление коллекции.

        Returns:
            str: Строка с количеством слов в коллекции.
        """
        return f"Колода карт Anki, total_words: {len(self._words)}"

    def get_random_word(self):
        """Возвращает случайное слово из коллекции (без перевода).

        Returns:
            str: Случайное слово из ``_words``.

        Raises:
            ValueError: Если коллекция пуста.
        """
        if not self._words:
            raise ValueError("Коллекция слов пуста — нельзя получить случайное слово")
        return choice(list(self._words.keys()))

    def get_translation(self, word):
        """Возвращает перевод указанного слова.

        Искомое слово нормализуется через :meth:`normalize_word`.

        Args:
            word (str): Слово, перевод которого нужно получить.

        Returns:
            str: Перевод слова из коллекции.

        Raises:
            ValueError: Если слово не найдено в коллекции или ``word`` не строка.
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

        Оба аргумента нормализуются через :meth:`normalize_word`.

        Args:
            word (str): Слово для проверки.
            translation (str): Предполагаемый перевод.

        Returns:
            bool: ``True``, если перевод совпадает с сохранённым, иначе ``False``.

        Raises:
            ValueError: Если ``word`` отсутствует в коллекции или аргументы
                не являются строками.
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
