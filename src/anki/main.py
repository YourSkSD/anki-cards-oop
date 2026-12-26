import argparse
import pathlib

from anki.anki import Anki
from anki.loader import loader_registry
from anki.ui import TextUI


class GameContext:
    """Контекстный менеджер жизненного цикла игры.

    При входе в контекст загружает слова из загрузчика в экземпляр Anki.
    При выходе — сохраняет слова обратно через загрузчик, даже если тело
    контекста завершилось ошибкой.
    """

    def __init__(self, loader, anki):
        """Инициализирует контекст.

        Args:
            loader: Экземпляр загрузчика с методами ``load_words`` и ``save_words``.
            anki (Anki): Экземпляр игры.
        """
        self._loader = loader
        self._anki = anki

    def __enter__(self):
        """Загружает слова в экземпляр Anki.

        Returns:
            GameContext: Сам контекст (позволяет использовать ``as``).
        """
        words = self._loader.load_words()
        # Сеттер words валидирует и нормализует словарь.
        self._anki.words = words
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Сохраняет слова через загрузчик.

        Вызывается всегда — и при нормальном завершении, и при исключении.

        Args:
            exc_type: Тип исключения (или None).
            exc_val: Значение исключения (или None).
            exc_tb: Трейсбек (или None).

        Returns:
            bool | None: ``False`` — не подавлять исключения.
        """
        self._loader.save_words(self._anki.words)
        return False


def get_loader(source):
    """Автоматически выбирает загрузчик в зависимости от ``source``."""
    if source.startswith("http"):
        identity = "http"
        args = {"url": source}
    else:
        identity = pathlib.Path(source).suffix
        args = {"file_path": source}

    loader_cls = loader_registry.get_loader(identity)
    return loader_cls(**args)


def main():
    parser = argparse.ArgumentParser(prog="anki")
    parser.add_argument(
        "--source",
        default="./words.txt",
        help="Путь до файла или URL для загрузки слов",
        metavar="SOURCE_PATH",
    )
    args = parser.parse_args()

    loader = get_loader(args.source)
    anki = Anki()

    with GameContext(loader, anki):
        ui = TextUI(anki)
        ui.main_loop()


if __name__ == "__main__":
    main()
