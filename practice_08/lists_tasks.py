from __future__ import annotations


def replace_first_20(numbers: list[int]) -> list[int]:
    result = numbers.copy()
    try:
        index = result.index(20)
    except ValueError:
        return result
    result[index] = 200
    return result


def remove_empty_strings(strings: list[str]) -> list[str]:
    return list(filter(None, (item.strip() for item in strings)))


def square_numbers(numbers: list[int | float]) -> list[int | float]:
    return [number**2 for number in numbers]


def remove_all_20(numbers: list[int]) -> list[int]:
    return [number for number in numbers if number != 20]


def main() -> None:
    numbers = [5, 20, 12, 20, 7]
    strings = ["Python", "", "  ", "PyQt", "Lists"]
    print("Исходный список:", numbers)
    print("Замена первого 20 на 200:", replace_first_20(numbers))
    print("Удаление пустых строк:", remove_empty_strings(strings))
    print("Квадраты чисел:", square_numbers(numbers))
    print("Удаление всех 20:", remove_all_20(numbers))


if __name__ == "__main__":
    main()
