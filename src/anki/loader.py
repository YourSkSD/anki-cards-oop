from pathlib import Path
import json
import requests


class LoaderRegistry:
    """Реестр загрузчиков слов, сопоставляющий идентификатор формата и класс."""

    def __init__(self):
        self._registry = {}

    def register(self, ident):
        """Регистрирует класс-загрузчик в реестре.

        Args:
            ident (str): Идентификатор формата (например, ``".txt"`` или ``"http"``).

        Returns:
            callable: Декоратор, который регистрирует класс и возвращает его без изменений.
        """

        def decorator(cls):
            self._registry[ident] = cls
            return cls

        return decorator

    def get_loader(self, ident):
        """Возвращает класс загрузчика по идентификатору.

        Args:
            ident (str): Идентификатор формата.

        Returns:
            type: Класс-загрузчик.

        Raises:
            ValueError: Если идентификатор не зарегистрирован.
        """
        try:
            return self._registry[ident]
        except KeyError:
            raise ValueError(f"Неизвестный тип источника слов: {ident}")


loader_registry = LoaderRegistry()


class BaseFileLoader:
    """Базовый класс для загрузчиков слов.

    Содержит общую логику работы с файлом (путь, проверка, чтение/запись,
    валидация словаря) и определяет два абстрактных метода для форматов
    данных: ``_load_from_file`` и ``_save_to_file``.
    """

    DEFAULT_FILE_PATH = "./words.txt"

    def __init__(self, *, file_path=None):
        """Инициализирует загрузчик путём к файлу.

        Args:
            file_path (str | pathlib.Path | None): Путь к файлу.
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

    def load_words(self):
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

    def save_words(self, words):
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
            return self._save_to_file(words, f)

    def _load_from_file(self, file_object):
        """Реализует логику загрузки данных определённого формата из ``file_object``.

        Метод должен быть переопределён в наследниках.

        Args:
            file_object (FileLike): Открытый файловый объект для чтения.

        Returns:
            dict[str, str]: Словарь с загруженными словами.

        Raises:
            NotImplementedError: Если метод не переопределён в наследнике.
        """
        raise NotImplementedError

    def _save_to_file(self, words, file_object):
        """Реализует логику сохранения слов в определённом формате в ``file_object``.

        Метод должен быть переопределён в наследниках.

        Args:
            words (dict[str, str]): Словарь слов и переводов.
            file_object (FileLike): Открытый файловый объект для записи.

        Returns:
            None: Метод ничего не возвращает.

        Raises:
            NotImplementedError: Если метод не переопределён в наследнике.
        """
        raise NotImplementedError


@loader_registry.register(".txt")
class TextFileLoader(BaseFileLoader):
    """Загрузчик слов из текстового файла формата ``слово,перевод``."""

    DEFAULT_FILE_PATH = "./words.txt"

    def _load_from_file(self, file_object):
        """Загружает слова из текстового файла формата ``слово,перевод``.

        Args:
            file_object (FileLike): Открытый файловый объект для чтения.

        Returns:
            dict[str, str]: Словарь вида ``{"слово": "перевод"}``.
        """
        words = {}
        for line in file_object:
            word, translation = line.split(",")
            words[word.strip()] = translation.strip()
        return words

    def _save_to_file(self, words, file_object):
        """Сохраняет слова в текстовый файл формата ``слово,перевод``.

        Args:
            words (dict[str, str]): Словарь вида ``{"слово": "перевод"}``.
            file_object (FileLike): Открытый файловый объект для записи.

        Returns:
            None: Метод ничего не возвращает.
        """
        for word, translation in words.items():
            file_object.write(f"{word},{translation}\n")


@loader_registry.register(".tsv")
class TSVFileLoader(BaseFileLoader):
    """Загрузчик слов из TSV-файла формата ``слово<TAB>перевод``."""

    DEFAULT_FILE_PATH = "./words.tsv"

    def _load_from_file(self, file_object):
        """Загружает слова из TSV-файла формата ``слово<TAB>перевод``.

        Args:
            file_object (FileLike): Открытый файловый объект для чтения.

        Returns:
            dict[str, str]: Словарь вида ``{"слово": "перевод"}``.
        """
        words = {}
        for line in file_object:
            word, translation = line.split("\t")
            words[word.strip()] = translation.strip()
        return words

    def _save_to_file(self, words, file_object):
        """Сохраняет слова в TSV-файл формата ``слово<TAB>перевод``.

        Args:
            words (dict[str, str]): Словарь вида ``{"слово": "перевод"}``.
            file_object (FileLike): Открытый файловый объект для записи.

        Returns:
            None: Метод ничего не возвращает.
        """
        for word, translation in words.items():
            file_object.write(f"{word}\t{translation}\n")


@loader_registry.register(".json")
class JsonFileLoader(BaseFileLoader):
    """Загрузчик слов из JSON-файла.

    Формат файла: JSON-объект вида ``{"слово": "перевод"}``.
    При записи используется отступ ``indent=2`` и ``ensure_ascii=False``
    для сохранения кириллицы в читаемом виде.
    """

    DEFAULT_FILE_PATH = "./words.json"

    def _load_from_file(self, file_object):
        """Загружает слова из JSON-файла.

        Args:
            file_object (FileLike): Открытый файловый объект для чтения.

        Returns:
            dict[str, str]: Словарь вида ``{"слово": "перевод"}``.
        """
        return json.load(file_object)

    def _save_to_file(self, words, file_object):
        """Сохраняет слова в JSON-файл с отступами и кириллицей.

        Args:
            words (dict[str, str]): Словарь вида ``{"слово": "перевод"}``.
            file_object (FileLike): Открытый файловый объект для записи.

        Returns:
            None: Метод ничего не возвращает.
        """
        json.dump(words, file_object, ensure_ascii=False, indent=2)


@loader_registry.register("http")
class JsonNetworkLoader:
    """Загрузчик слов из удалённого JSON по HTTP.

    Не наследуется от :class:`BaseFileLoader`, но реализует тот же
    интерфейс: :meth:`load_words` и :meth:`save_words`.
    """

    def __init__(self, url):
        """Инициализирует загрузчик URL-адресом.

        Args:
            url (str): Адрес, по которому доступен JSON со словами.
        """
        self.url = url

    def load_words(self):
        """Загружает слова по HTTP из ``self.url``.

        Returns:
            dict[str, str]: Словарь вида ``{"слово": "перевод"}``.
        """
        response = requests.get(self.url)
        response.raise_for_status()
        return response.json()

    def save_words(self, *args, **kwargs):
        """Заглушка: сохранение в удалённый источник не поддерживается.

        Returns:
            None: Метод ничего не делает.
        """
        pass
