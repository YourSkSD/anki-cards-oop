from pathlib import Path


class TextFileLoader:
    def __init__(self, *, file_path="./words.txt"):
        # Преобразуем переданное значение в pathlib.Path.
        # Path() корректно обработает как str, так и уже готовый Path.
        path = Path(file_path)

        # Валидация: путь не должен быть директорией.
        if path.is_dir():
            raise ValueError(
                f"Параметр 'file_path' не должен указывать на директорию: {path!r}"
            )

        # Атрибут создаётся только на уровне экземпляра.
        self.file_path = path
