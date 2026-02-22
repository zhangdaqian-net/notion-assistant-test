"""FizzBuzz implementation."""


def fizzbuzz(n: int) -> str:
    """Return the FizzBuzz value for a given integer.

    Returns:
        "FizzBuzz" if n is divisible by both 3 and 5,
        "Fizz"     if n is divisible by 3 only,
        "Buzz"     if n is divisible by 5 only,
        str(n)     otherwise.

    Args:
        n: The integer to evaluate.

    Examples:
        >>> fizzbuzz(1)
        '1'
        >>> fizzbuzz(3)
        'Fizz'
        >>> fizzbuzz(5)
        'Buzz'
        >>> fizzbuzz(15)
        'FizzBuzz'
    """
    if n % 15 == 0:
        return "FizzBuzz"
    if n % 3 == 0:
        return "Fizz"
    if n % 5 == 0:
        return "Buzz"
    return str(n)
