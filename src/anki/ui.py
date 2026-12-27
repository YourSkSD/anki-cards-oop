import textwrap

from collections.abc import Callable
from anki.anki import Anki


class TextUI:
    """Пользовательский интерфейс игры Anki.

    Отвечает за отрисовку меню, ввод пользователя и взаимодействие
    с экземпляром :class:`Anki`, переданным при инициализации.
    """

    STOP_WORD: str = "stop"

    _anki_game: Anki

    def __init__(self, anki: Anki) -> None:
        """Инициализирует интерфейс с экземпляром игры.

        Args:
            anki (Anki): Экземпляр игры, с которым будет работать интерфейс.
        """
        self._anki_game = anki
        self._is_running = False

        # (Функция, описание, условие_видимости)
        self._command_definition: list[
            tuple[Callable[..., None], str, Callable[..., bool]]
        ] = [
            (self.start_game, "Начать игру", lambda: len(self._anki_game) > 0),
            (self.add_words, "Добавить слова", lambda: True),
            (
                self.train_until_mistake,
                "Тренировка до первой ошибки",
                lambda: len(self._anki_game) > 0,
            ),
            (
                self.train_until_time_runs_out,
                "Тренировка на время",
                lambda: len(self._anki_game) > 0,
            ),
            (self.show_words, "Показать все слова", lambda: len(self._anki_game) > 0),
            (
                self.find_translation,
                "Найти перевод",
                lambda: len(self._anki_game) > 0,
            ),
            (self.stop, "Выход", lambda: True),
        ]

    def stop(self):
        self._is_running = False

    def start_game(self) -> None:
        """Запускает тренировку: случайное слово → ввод перевода → проверка.

        Игра продолжается до ввода ``STOP_WORD``.
        """
        print(f"Введите '{self.STOP_WORD}' для завершения игры.")
        while True:
            try:
                word = self._anki_game.get_random_word()
            except ValueError as e:
                print(e)
                return

            answer = input(f"Перевод слова '{word}': ").strip()
            if answer == self.STOP_WORD:
                print("Игра завершена.")
                break

            if self._anki_game.check_translation(word, answer):
                print("Правильно!")
            else:
                correct = self._anki_game.get_translation(word)
                print(f"Неправильно. Правильный перевод: {correct}")

    def add_words(self) -> None:
        """Добавляет новые слова в коллекцию.

        Ввод продолжается до ввода ``STOP_WORD``.
        """
        print(f"Введите '{self.STOP_WORD}' для завершения добавления слов.")
        while True:
            word = input("Слово: ").strip()
            if word == self.STOP_WORD:
                print("Добавление слов завершено.")
                break
            translation = input("Перевод: ").strip()
            if translation == self.STOP_WORD:
                print("Добавление слов завершено.")
                break
            self._anki_game.add_word(word, translation)
            print(f"Добавлено: {word} — {translation}")

    def show_words(self) -> None:
        """Выводит все слова и их переводы в формате «слово - перевод»."""
        total = len(self._anki_game)
        print(f"Всего слов: {total}")
        for word, translation in self._anki_game:
            print(f"{word} - {translation}")

    def get_available_commands(self) -> list[tuple[Callable[..., None], str]]:
        """Возвращает доступные команды для меню."""
        commands = []
        for func, description, is_visible in self._command_definition:
            if is_visible():
                commands.append((func, description))
        return commands

    def main_loop(self) -> None:
        """Главный цикл с умным меню."""
        self._is_running = True

        while self._is_running:
            menu_choices: list[str] = []
            commands: dict[str, Callable[..., None]] = {}

            for i, (func, description) in enumerate(self.get_available_commands(), 1):
                menu_choices.append(f"{i}. {description}")
                commands[str(i)] = func

            print("Меню:\n" + "\n".join(menu_choices))
            choice = input("Выберите пункт: ").strip()

            if choice in commands:
                commands[choice]()
            else:
                print("Неверный пункт меню")
            print()

    def train_until_mistake(self) -> None:
        """Тренировка до первой ошибки.

        Завершается при первом неправильном ответе или по вводу ``STOP_WORD``.
        Выводит статистику по завершении.
        """
        print(
            f"Удачной игры до первой ошибки! "
            f"Чтобы завершить игру введите: {self.STOP_WORD}"
        )
        training_session = self._anki_game.start_zero_mistakes_training()

        while training_session.active:
            word = training_session.get_random_word()
            print(f"Переведите слово: {word}")

            translation = input().strip()
            if translation == self.STOP_WORD:
                training_session.end_session()
                break

            is_correct = training_session.check_translation(word, translation)
            if is_correct:
                print("Все верно!")
            else:
                print(
                    f"Неправильно, ваш вариант {translation!r}, "
                    f"правильный перевод: {self._anki_game.get_translation(word)}"
                )
                break

        user_stat = training_session.get_stat()
        print(
            f"Итоговый счёт: {user_stat['correct_answers']}, "
            f"время игры: {user_stat['total_time']:.3f} секунд"
        )

    def find_translation(self) -> None:
        """Находит перевод слова, введённого пользователем.

        Запрашивает слово, проверяет наличие в словаре и выводит перевод,
        если слово найдено. Если слова нет — сообщает об этом.
        """
        word = input("Введите слово для поиска: ").strip()

        if word in self._anki_game:
            translation = self._anki_game.get_translation(word)
            print(f"Перевод слова '{word}': {translation}")
        else:
            print(f"Слово '{word}' не найдено в словаре.")

    def train_until_time_runs_out(self) -> None:
        """Тренировка с ограничением по времени.

        Args:
            time_limit (float): Лимит времени в секундах.
        """
        time_str = input("Введите лимит времени в секундах: ").strip()
        time_limit = float(time_str)
        print(
            f"Удачной игры! У вас {time_limit} секунд. "
            f"Чтобы завершить игру введите: {self.STOP_WORD}"
        )
        training_session = self._anki_game.start_time_limited_training(time_limit)

        while training_session.active:
            word = training_session.get_random_word()
            print(f"Переведите слово: {word}")
            translation = input().strip()
            if translation == self.STOP_WORD:
                training_session.end_session()
                break
            is_correct = training_session.check_translation(word, translation)
            if is_correct:
                print("Все верно!")
            else:
                print(
                    f"Неправильно, ваш вариант {translation!r}, "
                    f"правильный перевод: {self._anki_game.get_translation(word)}"
                )

        user_stat = training_session.get_stat()
        print(
            f"Итоговый счёт: {user_stat['correct_answers']}, "
            f"время игры: {user_stat['total_time']:.3f} секунд"
        )
