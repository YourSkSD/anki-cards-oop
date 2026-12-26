import textwrap

from anki.anki import Anki


class TextUI:
    """Пользовательский интерфейс игры Anki.

    Отвечает за отрисовку меню, ввод пользователя и взаимодействие
    с экземпляром :class:`Anki`, переданным при инициализации.
    """

    MENU: str = textwrap.dedent("""\
        Меню:
        1. Начать игру
        2. Добавить слова
        3. Вывод всех слов
        4. Тренировка до первой ошибки
        5. Выход
        """)

    STOP_WORD: str = "stop"

    _anki_game: Anki

    def __init__(self, anki: Anki) -> None:
        """Инициализирует интерфейс с экземпляром игры.

        Args:
            anki (Anki): Экземпляр игры, с которым будет работать интерфейс.
        """
        self._anki_game = anki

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

    def main_loop(self) -> None:
        """Главный цикл: рисует меню и обрабатывает выбор пользователя."""
        while True:
            print(self.MENU)
            choice = input("Выберите пункт меню: ").strip()

            if choice == "1":
                self.start_game()
            elif choice == "2":
                self.add_words()
            elif choice == "3":
                self.show_words()
            elif choice == "4":
                self.train_until_mistake()
            elif choice == "5":
                print("Выход.")
                break
            else:
                print("Некорректный выбор. Попробуйте снова.")

    def train_until_mistake(self) -> None:
        """Тренировка до первой ошибки.

        Завершается при первом неправильном ответе или по вводу ``STOP_WORD``.
        Выводит статистику по завершении.
        """
        print(f"Введите '{self.STOP_WORD}' для завершения тренировки.")
        self._anki_game.start_session()

        try:
            while True:
                try:
                    word = self._anki_game.get_random_word()
                except ValueError as e:
                    print(e)
                    break

                answer = input(f"Перевод слова '{word}': ").strip()
                if answer == self.STOP_WORD:
                    print("Тренировка завершена досрочно.")
                    break

                if self._anki_game.check_translation(word, answer):
                    print("Правильно!")
                else:
                    print("Ошибка! Тренировка до первой ошибки завершена.")
                    break
        finally:
            if self._anki_game._session_active:
                self._anki_game.end_session()
            stats = self._anki_game.last_session_stats
            print(
                f"Правильных ответов: {stats['correct_answers']}, "
                f"время: {stats['total_time']:.2f} с"
            )
