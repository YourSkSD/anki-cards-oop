import argparse
import pathlib

from anki.anki import Anki
from anki.loader import TextFileLoader, TSVFileLoader, JsonFileLoader, JsonNetworkLoader

# from anki.loaders import JsonNetworkLoader
from anki.ui import TextUI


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
    if source.startswith(("http://", "https://")):
        return JsonNetworkLoader(url=source)

    loaders = {
        ".txt": TextFileLoader,
        ".tsv": TSVFileLoader,
        ".json": JsonFileLoader,
    }

    file_path = pathlib.Path(source)

    try:
        loader_cls = loaders[file_path.suffix]
        return loader_cls(file_path=str(file_path))
    except KeyError:
        raise ValueError(f"Неизвестный тип источника слов: {source}")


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
