import argparse
import pathlib
from types import TracebackType
from typing import Any, Protocol

from anki.anki import Anki
from anki.loader import LoaderProtocol, loader_registry
from anki.ui import TextUI


class GameContext:
    """Контекстный менеджер жизненного цикла игры."""

    _loader: LoaderProtocol
    _anki: Anki

    def __init__(self, loader: LoaderProtocol, anki: Anki) -> None:
        self._loader = loader
        self._anki = anki

    def __enter__(self) -> "GameContext":
        words = self._loader.load_words()
        self._anki.words = words
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self._loader.save_words(self._anki.words)


def get_loader(source: str) -> LoaderProtocol:
    """Возвращает экземпляр загрузчика для ``source``."""
    loader_cls = loader_registry.get_loader(source)
    return loader_cls.from_source(source)


def main() -> None:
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
