import textwrap

from anki.anki import Anki


class TextUI:
    """Пользовательский интерфейс игры Anki.

    Отвечает за отрисовку меню, ввод пользователя и взаимодействие
    с экземпляром :class:`Anki`, переданным при инициализации.
    """

    MENU = textwrap.dedent("""\
        Меню:
        1. Начать игру
        2. Добавить слова
        3. Вывод всех слов
        4. Тренировка до первой ошибки
        5. Выход
        """)

    STOP_WORD = "stop"

    def __init__(self, anki):
        """Инициализирует интерфейс с экземпляром игры.

        Args:
            anki (Anki): Экземпляр игры, с которым будет работать интерфейс.
        """
        self._anki_game = anki

    def start_game(self):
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

    def add_words(self):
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

    def show_words(self):
        """Выводит все слова и их переводы в формате «слово - перевод»."""
        words = self._anki_game.get_words()
        if not words:
            print("Коллекция пуста.")
            return
        for word, translation in words.items():
            print(f"{word} - {translation}")

    def main_loop(self):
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
                print("Данная функциональность ещё не реализована")
            elif choice == "5":
                print("Выход.")
                break
            else:
                print("Некорректный выбор. Попробуйте снова.")
