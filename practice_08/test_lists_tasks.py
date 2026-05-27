from lists_tasks import remove_all_20, remove_empty_strings, replace_first_20, square_numbers


def test_replace_first_20():
    assert replace_first_20([1, 20, 3, 20]) == [1, 200, 3, 20]
    assert replace_first_20([1, 2, 3]) == [1, 2, 3]


def test_remove_empty_strings():
    assert remove_empty_strings(["a", "", "  ", "b"]) == ["a", "b"]


def test_square_numbers():
    assert square_numbers([2, -3, 4]) == [4, 9, 16]


def test_remove_all_20():
    assert remove_all_20([20, 1, 20, 2]) == [1, 2]
