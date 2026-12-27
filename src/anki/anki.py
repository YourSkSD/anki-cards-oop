import time
from collections.abc import Iterator
from copy import deepcopy
from random import choice
from typing import Any, TypedDict


class SessionStats(TypedDict):
    """Статистика завершённой тренировочной сессии."""

    correct_answers: int
    total_time: float


class TrainingSession:
    """Базовый класс тренировочной сессии.

    Хранит состояние тренировки и делегирует часть работы экземпляру Anki.
    """

    active: bool
    _anki: "Anki"
    _start_time: float
    _end_time: float
    _user_score: int
    _last_word: str | None

    def __init__(self, anki: "Anki") -> None:
        """Инициализирует тренировочную сессию.

        Args:
            anki (Anki): Экземпляр игры, с которым работает тренировка.
        """
        self.active = True
        self._anki = anki
        self._start_time = time.time()
        self._end_time = self._start_time
        self._user_score = 0
        self._last_word = None

    def get_random_word(self) -> str:
        """Возвращает случайное слово для тренировки.

        Returns:
            str: Случайное слово из коллекции.

        Raises:
            ValueError: Если сессия не активна.
        """
        if not self.active:
            raise ValueError("Тренировочная сессия не активна")
        word = self._anki.get_random_word()
        self._last_word = word
        return word

    def check_translation(self, word: str, translation: str) -> bool:
        """Проверяет перевод слова.

        Args:
            word (str): Слово для проверки.
            translation (str): Предполагаемый перевод.

        Returns:
            bool: ``True``, если перевод верен, иначе ``False``.

        Raises:
            ValueError: Если сессия не активна.
        """
        if not self.active:
            raise ValueError("Тренировочная сессия не активна")

        if self._last_word is None:
            raise ValueError(
                "Работаем только с последним выданным словом. "
                "Сначала получите слово через get_random_word()."
            )

        if self._anki.normalize_word(word) != self._last_word:
            self.end_session()
            raise ValueError("Работаем только с последним выданным словом.")

        result = self._anki.check_translation(word, translation)
        self._last_word = None
        return result

    def end_session(self) -> None:
        """Завершает тренировочную сессию.

        Raises:
            ValueError: Если сессия не активна.
        """
        if not self.active:
            raise ValueError("Тренировочная сессия не активна")
        self.active = False
        self._end_time = time.time()
        self._anki.end_session()

    def get_stat(self) -> dict[str, Any]:
        """Возвращает статистику тренировочной сессии.

        Returns:
            dict[str, Any]: Словарь с ключами ``correct_answers`` и ``total_time``.
        """
        if self.active:
            total_time = time.time() - self._start_time
        else:
            total_time = self._end_time - self._start_time

        return {
            "correct_answers": self._user_score,
            "total_time": total_time,
        }


class ZeroMistakesTraining(TrainingSession):
    """Тренировка до первой ошибки."""

    def check_translation(self, word: str, translation: str) -> bool:
        """Проверяет перевод и завершает сессию при ошибке.

        Args:
            word (str): Слово для проверки.
            translation (str): Предполагаемый перевод.

        Returns:
            bool: ``True``, если перевод верен, иначе ``False``.
        """
        is_correct = super().check_translation(word, translation)

        if is_correct:
            self._user_score += 1
        else:
            self.end_session()

        return is_correct


class TimeLimitedTraining(TrainingSession):
    """Тренировка с ограничением по времени."""

    _time_limit: float

    def __init__(self, anki: "Anki", time_limit: float = 60.0) -> None:
        """Инициализирует тренировку с лимитом времени.

        Args:
            anki (Anki): Экземпляр игры.
            time_limit (float): Лимит времени в секундах. По умолчанию 60.
        """
        super().__init__(anki)
        self._time_limit = time_limit

    def end_session(self) -> None:
        if not self.active:
            raise ValueError("Тренировочная сессия не активна")
        self.active = False
        self._end_time = time.time()
        self._anki.end_session()

    def check_translation(self, word: str, translation: str) -> bool:
        """Проверяет перевод слова.

        Проверяет, что переданное слово совпадает с последним выданным
        через :meth:`get_random_word`. После проверки слово «используется».

        Args:
            word (str): Слово для проверки.
            translation (str): Предполагаемый перевод.

        Returns:
            bool: ``True``, если перевод верен, иначе ``False``.

        Raises:
            ValueError: Если сессия не активна, слово не совпадает
                с последним выданным или не было получено новое слово.
        """
        is_correct = super().check_translation(word, translation)

        if is_correct:
            self._user_score += 1

        elapsed = time.time() - self._start_time
        if elapsed >= self._time_limit:
            self.end_session()

        return is_correct


class Anki:
    """Коллекция слов и их переводов."""

    _words: dict[str, str]
    _session_active: bool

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
    def words(self, value: dict[str, str]) -> None:
        """Устанавливает новый словарь слов.

        Args:
            value (dict[str, str]): Новый словарь.

        Raises:
            ValueError: Если сессия активна или значение невалидно.
        """
        if self._session_active:
            raise ValueError(
                "Полное изменение слов недопустимо в ходе активной тренировки"
            )
        self._words = self._normalize_dict(value)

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

        Returns:
            str: Случайное слово.

        Raises:
            ValueError: Если коллекция пуста.
        """
        if not self._words:
            raise ValueError("Коллекция слов пуста")
        return choice(list(self._words.keys()))

    def get_translation(self, word: str) -> str:
        """Возвращает перевод указанного слова.

        Args:
            word (str): Слово, перевод которого нужно получить.

        Returns:
            str: Перевод слова из коллекции.

        Raises:
            ValueError: Если слово отсутствует или ``word`` не строка.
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

    def start_zero_mistakes_training(self) -> TrainingSession:
        """Начинает тренировку до первой ошибки.

        Returns:
            TrainingSession: Экземпляр ``ZeroMistakesTraining``.

        Raises:
            RuntimeError: Если сессия уже активна.
        """
        if self._session_active:
            raise RuntimeError("Нельзя начать тренировку, если она уже начата")
        self._session_active = True
        return ZeroMistakesTraining(self)

    def start_time_limited_training(self, time_limit: float = 60.0) -> TrainingSession:
        """Начинает тренировку с ограничением по времени.

        Args:
            time_limit (float): Лимит времени в секундах.

        Returns:
            TrainingSession: Экземпляр ``TimeLimitedTraining``.

        Raises:
            RuntimeError: Если сессия уже активна.
        """
        if self._session_active:
            raise RuntimeError("Нельзя начать тренировку, если она уже начата")
        self._session_active = True
        return TimeLimitedTraining(self, time_limit=time_limit)

    def end_session(self) -> None:
        """Завершает активную тренировочную сессию.

        Raises:
            RuntimeError: Если сессия не активна.
        """
        if not self._session_active:
            raise RuntimeError("Нельзя завершить неактивную сессию тренировки")
        self._session_active = False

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
