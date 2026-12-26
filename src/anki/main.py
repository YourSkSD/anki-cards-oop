import argparse
import pathlib

from anki.anki import Anki
from anki.ui import TextUI
from anki.loader import (
    TextFileLoader,
    TSVFileLoader,
    JsonFileLoader,
    JsonNetworkLoader,
    loader_registry,
)


def get_loader(source):
    """Выбирает реализацию загрузчика в зависимости от ``source``.

    Если ``source`` начинается с ``http`` или ``https`` — возвращает
    :class:`JsonNetworkLoader`. Иначе определяет загрузчик по расширению
    файла (``.txt``, ``.tsv``, ``.json``).

    Args:
        source (str): Путь к файлу или URL.

    Returns:
        Объект загрузчика с методами ``load_words`` и ``save_words``.

    Raises:
        ValueError: Если расширение файла неизвестно.
    """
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

    anki = Anki(words=loader.load_words())

    ui = TextUI(anki)
    ui.main_loop()


if __name__ == "__main__":
    main()
