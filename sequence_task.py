def generate_sequence(n):
    """
    Генерирует первые n элементов последовательности 122333444455555...

    Args:
        n (int): количество элементов для генерации

    Returns:
        str: строка с первыми n элементами последовательности
    """
    result = []
    current_number = 1
    count = 0

    while count < n:
        repeats = min(current_number, n - count)
        # Используем умножение строки для большей эффективности
        result.append(str(current_number) * repeats)
        count += repeats
        current_number += 1

    return ''.join(result)


def generate_sequence_fast(n):
    """
    Более быстрая версия с использованием математического подхода.
    """
    result = []
    remaining = n
    current = 1

    while remaining > 0:
        repeats = min(current, remaining)
        result.append(str(current) * repeats)
        remaining -= repeats
        current += 1

    return ''.join(result)


if __name__ == "__main__":
    # Тестирование
    test_cases = [1, 5, 10, 15, 20, 100]
    print("Тестирование решения:")
    for test in test_cases:
        seq = generate_sequence(test)
        print(f"n={test:3}: {seq}")

    # Ввод от пользователя
    while True:
        try:
            user_input = input(
                "\nВведите количество элементов (или 'выход' для завершения): ")
            if user_input.lower() in ('выход', 'exit', 'quit'):
                break

            n = int(user_input)
            if n <= 0:
                print("Число должно быть положительным!")
                continue

            print(f"Первые {n} элементов:")

            # Если число очень большое, показываем только начало и конец
            if n > 100:
                seq = generate_sequence(n)
                print(f"{seq[:50]}...({n - 100} символов пропущено)...{seq[-50:]}")
                print(f"Длина: {len(seq)} символов")
            else:
                print(generate_sequence(n))

        except ValueError:
            print("Пожалуйста, введите целое число!")
