from copy import deepcopy
from random import choice
from typing import Any, Iterator, TypedDict
import time


class SessionStats(TypedDict):
    """Статистика завершённой тренировочной сессии."""

    correct_answers: int
    total_time: float


class Anki:
    """Коллекция слов и их переводов."""

    _words: dict[str, str]
    _session_active: bool
    _session_start_time: float
    _session_user_score: int
    _current_word: str | None
    last_session_stats: SessionStats

    def __init__(self, *, words: dict[str, str] | None = None) -> None:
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

        self._session_active = False
        self._session_start_time = 0.0
        self._session_user_score = 0
        self._current_word = None

        self.last_session_stats = {
            "correct_answers": 0,
            "total_time": 0.0,
        }

    @staticmethod
    def normalize_word(word: str) -> str:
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
    def _normalize_dict(words: dict[str, str]) -> dict[str, str]:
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

        normalized: dict[str, str] = {}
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
    def words(self) -> dict[str, str]:
        """Копия словаря слов и переводов.

        Returns:
            dict[str, str]: Новый словарь вида ``{"слово": "перевод"}``.
        """
        return deepcopy(self._words)

    @words.setter
    def words(self, new_words: dict[str, str]) -> None:
        """Устанавливает новый словарь слов.

        Args:
            new_words (dict[str, str]): Словарь вида ``{"слово": "перевод"}``.
                Ключи и значения нормализуются.

        Raises:
            ValueError: Если ``new_words`` не словарь или содержит
                нестроковые ключи/значения.
        """
        if self._session_active:
            raise ValueError("Нельзя изменять словарь во время активной тренировки")
        self._words = self._normalize_dict(new_words)

    def add_word(self, word: str, translation: str) -> None:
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

    def get_random_word(self) -> str:
        """Возвращает случайное слово из коллекции.

        Если активна тренировочная сессия, запоминает выданное слово
        как текущее для последующей проверки.

        Returns:
            str: Случайное слово.

        Raises:
            ValueError: Если коллекция пуста.
        """
        if not self._words:
            raise ValueError("Коллекция слов пуста")
        word = choice(list(self._words.keys()))
        if self._session_active:
            self._current_word = word
        return word

    def get_translation(self, word: str) -> str:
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

    def check_translation(self, word: str, translation: str) -> bool:
        """Проверяет корректность перевода слова.

        Если активна тренировочная сессия:
        - правильный ответ увеличивает счёт сессии;
        - неправильный ответ завершает сессию.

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

        if self._session_active:
            if self._current_word is None:
                self.end_session()
                raise ValueError("Работаем только с последним выданным словом...")
            if normalized_word != self._current_word:
                self.end_session()
                raise ValueError("Работаем только с последним выданным словом.")

        is_correct = self._words[normalized_word] == self.normalize_word(translation)

        if self._session_active:
            if is_correct:
                self._session_user_score += 1
            else:
                self.end_session()
            self._current_word = None

        return is_correct

    def __contains__(self, word: object) -> bool:
        """Проверяет наличие слова в коллекции."""
        if not isinstance(word, str):
            raise ValueError(
                f"Параметр 'word' должен быть строкой, "
                f"получено: {type(word).__name__}"
            )
        return self.normalize_word(word) in self._words

    def __iter__(self) -> Iterator[tuple[str, str]]:
        """Итерирует по парам (слово, перевод)."""
        return iter(self._words.items())

    def __len__(self) -> int:
        """Возвращает количество слов в коллекции."""
        return len(self._words)

    def __str__(self) -> str:
        """Текстовое представление коллекции."""
        return f"Колода карт Anki, total_words: {len(self._words)}"

    def start_session(self) -> None:
        """Начинает новую тренировочную сессию.

        Raises:
            RuntimeError: Если сессия уже активна.
        """
        if self._session_active:
            raise RuntimeError("Нельзя начать тренировку, если она уже начата")

        self._session_active = True
        self._session_start_time = time.time()
        self._session_user_score = 0

    def end_session(self) -> None:
        """Завершает текущую тренировочную сессию.

        Сохраняет статистику в :attr:`last_session_stats` и сбрасывает
        состояние сессии.

        Raises:
            RuntimeError: Если сессия не активна.
        """
        if not self._session_active:
            raise RuntimeError("Нельзя завершить неактивную сессию")

        self.last_session_stats = {
            "correct_answers": self._session_user_score,
            "total_time": time.time() - self._session_start_time,
        }

        self._session_active = False
        self._session_user_score = 0
        self._session_start_time = 0.0
        self._current_word = None
