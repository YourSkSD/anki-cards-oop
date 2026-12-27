import json
from collections.abc import Callable
from pathlib import Path
from typing import Protocol, TextIO, TypeVar, cast

import requests
from typing_extensions import Self


class LoaderProtocol(Protocol):
    """Протокол загрузчика слов."""

    @classmethod
    def from_source(cls, source: str) -> Self: ...

    def load_words(self) -> dict[str, str]: ...

    def save_words(self, words: dict[str, str]) -> None: ...


T = TypeVar("T")


class LoaderRegistry:
    """Реестр загрузчиков: предикат → класс загрузчика."""

    _registry: dict[type[LoaderProtocol], Callable[[str], bool]]

    def __init__(self) -> None:
        self._registry = {}

    def register(
        self,
        predicate: Callable[[str], bool],
    ) -> Callable[[type[LoaderProtocol]], type[LoaderProtocol]]:
        """Регистрирует класс-загрузчик с предикатом применимости.

        Args:
            predicate (Callable[[str], bool]): Функция, определяющая,
                подходит ли загрузчик для источника.

        Returns:
            Callable: Декоратор, регистрирующий класс.
        """

        def decorator(cls: type[LoaderProtocol]) -> type[LoaderProtocol]:
            self._registry[cls] = predicate
            return cls

        return decorator

    def get_loader(self, source: str) -> type[LoaderProtocol]:
        """Находит подходящий загрузчик для ``source``.

        Args:
            source (str): Путь к файлу или URL.

        Returns:
            type[LoaderProtocol]: Класс подходящего загрузчика.

        Raises:
            ValueError: Если ни один загрузчик не подошёл.
        """
        for loader_cls, predicate in self._registry.items():
            if predicate(source):
                return loader_cls
        raise ValueError(f"Неизвестный источник: {source}")


loader_registry = LoaderRegistry()


class BaseFileLoader:
    """Базовый класс для загрузчиков слов из локальных файлов."""

    DEFAULT_FILE_PATH: str = "./words.txt"
    _file_path: Path

    def __init__(self, *, file_path: str | Path | None = None) -> None:
        """Инициализирует загрузчик путём к файлу.

        Args:
            file_path (str | Path | None): Путь к файлу.
                Если не передан — используется ``self.DEFAULT_FILE_PATH``.

        Raises:
            ValueError: Если путь указывает на директорию.
        """
        if file_path is None:
            file_path = self.DEFAULT_FILE_PATH
        self._file_path = Path(file_path)
        if self._file_path.exists() and self._file_path.is_dir():
            raise ValueError(
                f"Путь {file_path} является директорией, а должен быть файлом"
            )

    @classmethod
    def from_source(cls, source: str) -> Self:
        """Создаёт экземпляр загрузчика по пути ``source``.

        Args:
            source (str): Путь к файлу.

        Returns:
            Self: Экземпляр загрузчика.
        """
        return cls(file_path=source)

    def load_words(self) -> dict[str, str]:
        """Загружает слова из файла.

        Если файл не существует — возвращает пустой словарь.
        Формат данных определяется методом :meth:`_load_from_file`
        в классе-наследнике.

        Returns:
            dict[str, str]: Словарь вида ``{"слово": "перевод"}``.
        """
        if not self._file_path.exists():
            return {}
        with self._file_path.open("r", encoding="utf-8") as f:
            return self._load_from_file(f)

    def save_words(self, words: dict[str, str]) -> None:
        """Сохраняет слова в файл, перезаписывая его содержимое.

        Формат данных определяется методом :meth:`_save_to_file`
        в классе-наследнике.

        Args:
            words (dict[str, str]): Словарь вида ``{"слово": "перевод"}``.

        Returns:
            None: Метод ничего не возвращает.

        Raises:
            ValueError: Если ``words`` не является словарём.
        """
        if not isinstance(words, dict):
            raise ValueError("Значением параметра `words` должен быть словарь")
        with self._file_path.open("w", encoding="utf-8") as f:
            self._save_to_file(words, f)

    def _load_from_file(self, file_object: TextIO) -> dict[str, str]:
        """Реализует логику загрузки данных определённого формата.

        Метод должен быть переопределён в наследниках.

        Args:
            file_object (TextIO): Открытый файловый объект для чтения.

        Returns:
            dict[str, str]: Словарь с загруженными словами.

        Raises:
            NotImplementedError: Если метод не переопределён.
        """
        return cast(dict[str, str], json.load(file_object))

    def _save_to_file(self, words: dict[str, str], file_object: TextIO) -> None:
        """Реализует логику сохранения слов в определённом формате.

        Метод должен быть переопределён в наследниках.

        Args:
            words (dict[str, str]): Словарь слов и переводов.
            file_object (TextIO): Открытый файловый объект для записи.

        Returns:
            None: Метод ничего не возвращает.

        Raises:
            NotImplementedError: Если метод не переопределён.
        """
        raise NotImplementedError


@loader_registry.register(lambda s: s.endswith(".txt"))
class TextFileLoader(BaseFileLoader):
    """Загрузчик слов из текстового файла формата ``слово,перевод``."""

    DEFAULT_FILE_PATH = "./words.txt"

    def _load_from_file(self, file_object: TextIO) -> dict[str, str]:
        """Загружает слова из текстового файла формата ``слово,перевод``.

        Args:
            file_object (TextIO): Открытый файловый объект для чтения.

        Returns:
            dict[str, str]: Словарь вида ``{"слово": "перевод"}``.
        """
        words: dict[str, str] = {}
        for line in file_object:
            word, translation = line.split(",")
            words[word.strip()] = translation.strip()
        return words

    def _save_to_file(self, words: dict[str, str], file_object: TextIO) -> None:
        """Сохраняет слова в текстовый файл формата ``слово,перевод``.

        Args:
            words (dict[str, str]): Словарь вида ``{"слово": "перевод"}``.
            file_object (TextIO): Открытый файловый объект для записи.

        Returns:
            None: Метод ничего не возвращает.
        """
        for word, translation in words.items():
            file_object.write(f"{word},{translation}\n")


@loader_registry.register(lambda s: s.endswith(".tsv"))
class TSVFileLoader(BaseFileLoader):
    """Загрузчик слов из TSV-файла формата ``слово<TAB>перевод``."""

    DEFAULT_FILE_PATH = "./words.tsv"

    def _load_from_file(self, file_object: TextIO) -> dict[str, str]:
        words: dict[str, str] = {}
        for line in file_object:
            word, translation = line.split("\t")
            words[word.strip()] = translation.strip()
        return words

    def _save_to_file(self, words: dict[str, str], file_object: TextIO) -> None:
        for word, translation in words.items():
            file_object.write(f"{word}\t{translation}\n")


@loader_registry.register(lambda s: s.endswith(".json"))
class JsonFileLoader(BaseFileLoader):
    """Загрузчик слов из JSON-файла."""

    DEFAULT_FILE_PATH = "./words.json"

    def _load_from_file(self, file_object: TextIO) -> dict[str, str]:
        return cast(dict[str, str], json.load(file_object))

    def _save_to_file(self, words: dict[str, str], file_object: TextIO) -> None:
        json.dump(words, file_object, ensure_ascii=False, indent=2)


@loader_registry.register(lambda s: s.startswith("http"))
class JsonNetworkLoader:
    """Загрузчик слов из удалённого JSON по HTTP."""

    url: str

    def __init__(self, url: str) -> None:
        self.url = url

    @classmethod
    def from_source(cls, source: str) -> Self:
        """Создаёт экземпляр загрузчика по URL ``source``.

        Args:
            source (str): URL для загрузки JSON.

        Returns:
            Self: Экземпляр загрузчика.
        """
        return cls(url=source)

    def load_words(self) -> dict[str, str]:
        """Загружает слова по HTTP из ``self.url``.

        Returns:
            dict[str, str]: Словарь вида ``{"слово": "перевод"}``.
        """
        response = requests.get(self.url)
        response.raise_for_status()
        return cast(dict[str, str], response.json())

    def save_words(self, words: dict[str, str] | None = None) -> None:
        """Заглушка: сохранение в удалённый источник не поддерживается.

        Returns:
            None: Метод ничего не делает.
        """
        pass
