from trie import Trie


class Homework(Trie):
    def count_words_with_suffix(self, pattern) -> int:
        """Підраховує кількість слів у дереві, які закінчуються на pattern."""
        if not isinstance(pattern, str):
            raise TypeError("Параметр pattern має бути рядком.")

        count = 0
        for word in self.keys():
            if word.endswith(pattern):
                count += 1
        return count

    def has_prefix(self, prefix) -> bool:
        """Перевіряє, чи існує в дереві хоча б одне слово з префіксом prefix."""
        if not isinstance(prefix, str):
            raise TypeError("Параметр prefix має бути рядком.")

        current = self.root
        for char in prefix:
            if char not in current.children:
                return False
            current = current.children[char]

        return current.value is not None or len(current.children) > 0

    def has_word(self, word) -> bool:
        """Варіант №3: перевіряє точний збіг слова в дереві (повертає bool)."""
        if not isinstance(word, str):
            raise TypeError("Параметр word має бути рядком.")

        current = self.root
        for char in word:
            if char not in current.children:
                return False
            current = current.children[char]

        return current.value is not None

    def get_words_by_length(self, length) -> list:
        """Варіант №3: повертає список усіх слів заданої довжини."""
        if not isinstance(length, int) or isinstance(length, bool):
            raise TypeError("Параметр length має бути цілим числом.")
        if length < 0:
            raise ValueError("Довжина слова не може бути від'ємною.")

        result = []

        def search(node, current_word):
            if len(current_word) == length:
                if node.value is not None:
                    result.append(current_word)
                return

            for char, next_node in node.children.items():
                search(next_node, current_word + char)

        search(self.root, "")
        return result


if __name__ == "__main__":
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie.put(word, i)

    # --- Базові тести з шаблону ---
    assert trie.count_words_with_suffix("e") == 1     # apple
    assert trie.count_words_with_suffix("ion") == 1   # application
    assert trie.count_words_with_suffix("a") == 1     # banana
    assert trie.count_words_with_suffix("at") == 1    # cat
    assert trie.count_words_with_suffix("E") == 0     # перевірка регістру

    assert trie.has_prefix("app") is True             # apple, application
    assert trie.has_prefix("bat") is False
    assert trie.has_prefix("ban") is True             # banana
    assert trie.has_prefix("ca") is True              # cat
    assert trie.has_prefix("App") is False            # перевірка регістру

    # --- Тести для Варіанта №3 ---
    assert trie.has_word("apple") is True
    assert trie.has_word("app") is False              # це лише префікс, не слово
    assert trie.has_word("Apple") is False            # інший регістр
    assert trie.has_word("cat") is True

    assert trie.get_words_by_length(3) == ["cat"]
    assert trie.get_words_by_length(5) == ["apple"]
    assert trie.get_words_by_length(6) == ["banana"]
    assert trie.get_words_by_length(11) == ["application"]
    assert trie.get_words_by_length(4) == []

    # --- Перевірка обробки некоректних даних ---
    for bad_call in [
        lambda: trie.count_words_with_suffix(123),
        lambda: trie.has_prefix(None),
        lambda: trie.has_word(456),
        lambda: trie.get_words_by_length("5"),
    ]:
        try:
            bad_call()
            assert False, "Очікувалась помилка TypeError"
        except TypeError:
            pass

    try:
        trie.get_words_by_length(-1)
        assert False, "Очікувалась помилка ValueError"
    except ValueError:
        pass

    print("Слова у дереві:", trie.keys())
    print("count_words_with_suffix('e'):", trie.count_words_with_suffix("e"))
    print("count_words_with_suffix('ion'):", trie.count_words_with_suffix("ion"))
    print("has_prefix('app'):", trie.has_prefix("app"))
    print("has_prefix('bat'):", trie.has_prefix("bat"))
    print("has_word('apple'):", trie.has_word("apple"))
    print("has_word('app'):", trie.has_word("app"))
    print("get_words_by_length(5):", trie.get_words_by_length(5))
    print("get_words_by_length(6):", trie.get_words_by_length(6))
    print("\nУсі тести пройдено успішно!")
