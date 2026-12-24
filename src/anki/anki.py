from copy import deepcopy


class Anki:
    """Класс для работы с коллекцией слов и их переводов.

    Хранит словарь «слово → перевод» во внутреннем защищённом атрибуте
    ``_words``. Отвечает за нормализацию слов (приведение к нижнему регистру
    и удаление пробелов по краям) и добавление новых пар.

    Прямое изменение внутреннего словаря снаружи класса не предусмотрено:
    для чтения используйте :meth:`get_words`, для добавления — :meth:`add_word`.
    """

    def __init__(self, *, words=None):
        """Инициализирует коллекцию слов.

        Args:
            words (dict[str, str] | None): Необязательный словарь начальных
                пар «слово → перевод». Ключи и значения должны быть строками;
                они нормализуются через :meth:`normalize_word`. Если не передан,
                коллекция создаётся пустой.

        Raises:
            ValueError: Если ``words`` не является словарём или содержит
                ключи/значения не строкового типа.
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

    def __str__(self) -> str:
        return f"Колода карт Anki, total_words: {len(self._words)}"

    @staticmethod
    def normalize_word(word):
        """Нормализует слово: убирает пробелы по краям и приводит к нижнему регистру.

        Используется для обеспечения консистентности ключей и значений
        внутри коллекции: ``"  Hello  "`` и ``"hello"`` считаются одним словом.

        Args:
            word (str): Исходная строка для нормализации.

        Returns:
            str: Нормализованная строка — без пробелов по краям, в нижнем регистре.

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

        Оба значения нормализуются через :meth:`normalize_word` перед
        сохранением. Если нормализованный ключ уже существует, перевод
        перезаписывается.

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

        Копия создаётся через :func:`copy.deepcopy`, чтобы внешнее изменение
        возвращённого объекта не влияло на внутреннее состояние коллекции.

        Returns:
            dict[str, str]: Новый словарь вида ``{"слово": "перевод"}``.
        """
        return deepcopy(self._words)
