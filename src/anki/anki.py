class Anki:
    def __init__(self, *, words=None):
        # Не используем изменяемый объект по умолчанию.
        # words=None — маркер "значение не передано".
        if words is None:
            self.words = {}
            return

        # Валидация: должен быть словарём
        if not isinstance(words, dict):
            raise ValueError(
                f"Параметр 'words' должен быть словарём (dict), "
                f"получено: {type(words).__name__}"
            )

        # Валидация: все ключи и значения — строки
        for key, value in words.items():
            if not isinstance(key, str):
                raise ValueError(
                    f"Все ключи словаря 'words' должны быть строками, "
                    f"получен ключ типа {type(key).__name__}: {key!r}"
                )
            if not isinstance(value, str):
                raise ValueError(
                    f"Все значения словаря 'words' должны быть строками, "
                    f"получено значение типа {type(value).__name__}: {value!r}"
                )

        # Создаём атрибут на уровне экземпляра.
        # Копируем словарь, чтобы не разделять мутабельное состояние с вызывающим кодом.
        self.words = dict(words)
