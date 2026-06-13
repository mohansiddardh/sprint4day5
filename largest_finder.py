def find_largest(numbers):
    """Return the largest number in a list, or None for empty list."""
    if not numbers:
        return None
    largest = numbers[0]
    for num in numbers:
        if num > largest:
            largest = num
    return largest

if __name__ == "__main__":
    print('Largest number in [12, 45, 2, 89, 34]:', find_largest([12, 45, 2, 89, 34]))
