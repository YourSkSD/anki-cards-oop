from pathlib import Path


class TextFileLoader:
    """Класс для загрузки и сохранения слов в текстовый файл.

    Работает с файлом, путь к которому задаётся при создании экземпляра
    и хранится во внутреннем защищённом атрибуте ``_file_path`` (объект
    :class:`pathlib.Path`). Формат строки файла — ``слово,перевод``.
    """

    def __init__(self, *, file_path="./words.txt"):
        """Инициализирует загрузчик с путём к файлу.

        Args:
            file_path (str | pathlib.Path): Путь к файлу со словами.
                Преобразуется в :class:`pathlib.Path`. По умолчанию
                ``"./words.txt"``.

        Raises:
            ValueError: Если переданный путь указывает на директорию.
        """
        path = Path(file_path)
        if path.is_dir():
            raise ValueError(
                f"Параметр 'file_path' не должен указывать на директорию: {path!r}"
            )
        self._file_path = path

    def load_words(self):
        """Загружает слова из файла.

        Читает файл построчно в кодировке UTF-8. Каждая непустая строка
        должна иметь формат ``слово,перевод``; строки без запятой
        пропускаются. Если файл не существует, возвращается пустой словарь.

        Returns:
            dict[str, str]: Словарь вида ``{"слово": "перевод"}``.
                Пустой словарь, если файла нет или он не содержит валидных строк.
        """
        if not self._file_path.exists():
            return {}

        words = {}
        with self._file_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or "," not in line:
                    continue
                word, _, translation = line.partition(",")
                words[word.strip()] = translation.strip()
        return words

    def save_words(self, words):
        """Сохраняет слова в файл, перезаписывая его содержимое.

        Каждая пара записывается отдельной строкой в формате
        ``слово,перевод`` в кодировке UTF-8. Существующее содержимое файла
        полностью заменяется.

        Args:
            words (dict[str, str]): Словарь вида ``{"слово": "перевод"}``
                для сохранения.

        Returns:
            None: Метод ничего не возвращает.

        Raises:
            ValueError: Если ``words`` не является словарём.
        """
        if not isinstance(words, dict):
            raise ValueError(
                f"Параметр 'words' должен быть словарём (dict), "
                f"получено: {type(words).__name__}"
            )

        with self._file_path.open("w", encoding="utf-8") as f:
            for word, translation in words.items():
                f.write(f"{word},{translation}\n")

