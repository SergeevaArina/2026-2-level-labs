"""
Programming 2026.

Seminar 15.

Advanced Exception Handling: system exceptions, resilient console programs,
finally and return, Railway Oriented Programming, exception-handling decorators.
"""

# pylint: disable=broad-exception-caught, return-in-finally, lost-exception, consider-using-with, unused-argument, too-few-public-methods

import sys
from functools import wraps
from typing import Any, Callable

# 1. Exception hierarchy
#
# BaseException
# +-- KeyboardInterrupt
# +-- SystemExit
# +-- GeneratorExit
# +-- Exception
#     +-- EOFError
#     +-- ValueError
#     +-- OSError
#     +-- RuntimeError
#
# Except Exception does not catch KeyboardInterrupt or SystemExit.
# Bare except and except BaseException catch both, but should rarely be used.
# EOFError is an ordinary Exception, despite being relevant to console input.


# An ordinary exception is caught by except Exception.
try:
    int("abc")
except Exception as error:
    print("Ordinary exception:", type(error).__name__)


# SystemExit bypasses except Exception.
try:
    try:
        sys.exit(2)
    except Exception:
        print("This handler is not reached")
except SystemExit as error:
    print("SystemExit reached the outer handler:", error.code)


# 2. A long-running console application


def calculator_v1() -> None:
    """
    An exception terminates the loop when try is outside it.

    Returns:
        None: None
    """
    try:
        while True:
            raw = input("Integer (or quit): ")
            if raw == "quit":
                break
            print(100 / int(raw))
    except (ValueError, ZeroDivisionError) as error:
        print("Error:", error)


# calculator_v1()


def calculator_v2() -> None:
    """
    An exception terminates only the current iteration.

    Returns:
        None: None
    """
    while True:
        try:
            raw = input("Integer (or quit): ")
            if raw == "quit":
                break
            print(100 / int(raw))
        except (ValueError, ZeroDivisionError) as error:
            print("Error:", error)


# calculator_v2()


def calculator_v3() -> None:
    """
    Demonstrate why a bare except is dangerous.

    Returns:
        None: None
    """
    while True:
        try:
            raw = input("Integer (quit or exit): ")
            if raw == "quit":
                break
            if raw == "exit":
                sys.exit(0)
            print(100 / int(raw))
        except:  # pylint: disable=bare-except
            print("Caught an exception")


# calculator_v3()


def calculator_v4() -> None:
    """
    Recover from input errors, but respect termination signals.

    Returns:
        None: None
    """
    while True:
        try:
            raw = input("Integer (or quit): ")
            if raw == "quit":
                break
            print(100 / int(raw))
        except ValueError:
            print("Expected an integer")
        except ZeroDivisionError:
            print("Zero is not allowed")
        except EOFError:
            break


# calculator_v4()


# 3. Finally and return


def return_from_try() -> int:
    """
    Cleanup runs before the caller receives the result.

    Returns:
        int: The integer 10, after cleanup
    """
    try:
        print("try")
        return 10
    finally:
        print("finally")


print(return_from_try())


def suppress_error() -> int:
    """
    Anti-example: return in finally can suppress an exception.

    Returns:
        int: The integer 0, with the exception suppressed
    """
    try:
        raise ValueError("Lost error")
    finally:
        return 0


print(suppress_error())


def read_file(filename: str) -> str:
    """
    Close only a successfully opened file, even if reading fails.

    Args:
        filename (str): Filename to read

    Returns:
        str: File contents
    """
    file = open(filename, encoding="utf-8")
    try:
        return file.read()
    finally:
        file.close()


print(read_file(__file__)[:80])


# 4. Railway Oriented Programming (ROP)
#
# Success ----> parse ----> validate ----> calculate ----> Result.OK
#                 |            |               |
# Failure --------+------------+---------------+--------> Result.FAIL
# Each step returns a status and data. Failed results bypass later steps.
# On failure, data contains an explanatory message, not a successful value.


class Result:
    """
    Represent the status and data of an operation.
    """

    OK = "ok"
    FAIL = "fail"

    def __init__(self, status: str, data: Any) -> None:
        """
        Store an operation result.

        Args:
            status (str): Result.OK or Result.FAIL
            data (Any): Successful value or error message

        Returns:
            None: None
        """
        self.status = status
        self.data = data


def parse_integer(raw: str) -> Result:
    """
    Convert a string to an integer.

    Args:
        raw (str): String to convert

    Returns:
        Result: Integer or conversion error message
    """
    try:
        return Result(Result.OK, int(raw))
    except ValueError:
        return Result(Result.FAIL, "Expected an integer")


print(parse_integer("4").data)
print(parse_integer("abc").data)


def require_positive(number: int) -> Result:
    """
    Validate a positive integer.

    Args:
        number (int): Integer to validate

    Returns:
        Result: Original integer or validation error message
    """
    if number <= 0:
        return Result(Result.FAIL, "Expected a positive number")
    return Result(Result.OK, number)


print(require_positive(4).data)
print(require_positive(0).data)


def reciprocal(number: int) -> Result:
    """
    Calculate the reciprocal of a validated positive integer.

    Args:
        number (int): Positive integer

    Returns:
        Result: Successful reciprocal
    """
    return Result(Result.OK, 1 / number)


print(reciprocal(4).data)


def pipeline(raw: str) -> Result:
    """
    Compose operations using explicit status checks.

    Args:
        raw (str): String to process

    Returns:
        Result: Reciprocal or the first failure with its message
    """
    result = parse_integer(raw)
    if result.status == Result.FAIL:
        return result
    result = require_positive(result.data)
    if result.status == Result.FAIL:
        return result
    return reciprocal(result.data)


for example in ("4", "abc", "0", "-5"):
    outcome = pipeline(example)
    print(outcome.status, outcome.data)


# 5. Exceptions as information flow


class InvalidScoreError(Exception):
    """
    Carry the student identifier and invalid score to the caller.
    """

    def __init__(self, student_id: int, score: int) -> None:
        """
        Store information about an invalid score.

        Args:
            student_id (int): Student identifier
            score (int): Invalid score

        Returns:
            None: None
        """
        super().__init__("Score must be between 0 and 100")
        self.student_id = student_id
        self.score = score


def validate_score(student_id: int, score: int) -> int:
    """
    Validate a student score at the lowest level.

    Args:
        student_id (int): Student identifier
        score (int): Score to validate

    Returns:
        int: Valid score
    """
    if not 0 <= score <= 100:
        raise InvalidScoreError(student_id, score)
    return score


print(validate_score(7, 80))


def calculate_grade(student_id: int, score: int) -> str:
    """
    Calculate a grade without handling validation errors.

    Args:
        student_id (int): Student identifier
        score (int): Student score

    Returns:
        str: Grade for a valid score
    """
    return "pass" if validate_score(student_id, score) >= 50 else "fail"


print(calculate_grade(7, 80))

try:
    print(calculate_grade(7, 120))
except InvalidScoreError as error:
    print(f"Student {error.student_id}: invalid score {error.score}. {error}")


# 6. Exception-handling decorators
#
# @decorator
# def function(...): ...
# is equivalent to function = decorator(function).
# The decorator defines the policy; the wrapped function performs the work.


def trace_call(function: Callable[..., Any]) -> Callable[..., Any]:
    """
    Demonstrate the structure of a decorator and cleanup on failure.

    Args:
        function (Callable[..., Any]): Function to decorate

    Returns:
        Callable[..., Any]: Wrapped function with tracing and cleanup
    """

    @wraps(function)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        """
        Call the wrapped function and print tracing messages.

        Args:
            *args (Any): Positional arguments of the wrapped function
            **kwargs (Any): Keyword arguments of the wrapped function

        Returns:
            Any: Result of the wrapped function
        """
        print("Running:", function.__name__)
        try:
            return function(*args, **kwargs)
        finally:
            print("Finished:", function.__name__)

    return wrapper


@trace_call
def divide(a: float, b: float) -> float:
    """
    Divide two numbers, leaving error handling to the caller.

    Args:
        a (float): Dividend
        b (float): Divisor

    Returns:
        float: Quotient of a and b
    """
    return a / b


print(divide(10, 2))
try:
    divide(10, 0)
except ZeroDivisionError as error:
    print("Error:", error)


# TASKS /////////////////////////////////////////////////////////////


# Task 1:
def inspect_exception(error: BaseException) -> str:
    """
    Raise the supplied error and classify it using except blocks, not isinstance.

    Args:
        error (BaseException): Exception to raise and classify

    Returns:
        str: Classification of the supplied exception

    Requirements:
        - KeyboardInterrupt -> 'interrupt'.
        - SystemExit -> 'exit'. Print its code.
        - EOFError -> 'eof'.
        - Other Exception subclasses -> 'error'.
        - Do not intercept GeneratorExit.
    """
    # student implementation goes here


# inspect_exception(KeyboardInterrupt()) -> 'interrupt'
# inspect_exception(SystemExit(7)) -> 'exit', prints 7
# inspect_exception(EOFError()) -> 'eof'
# inspect_exception(ValueError()) -> 'error'


# Task 2:
def word_counter_console() -> None:
    """
    Implement an interactive word counter using while True.

    Returns:
        None: None

    Requirements:
        - Read a line of text in each iteration.
        - Print the number of whitespace-separated words.
        - Raise ValueError for empty or whitespace-only input.
        - Handle ValueError and continue to the next iteration.
        - Exit on 'quit', KeyboardInterrupt or EOFError.
        - Print 'Session finished' exactly once using finally.
        - Do not swallow SystemExit or unexpected exceptions.
    """
    # student implementation goes here


# Example session:
# > hello world
# 2
# >
# Empty text
# > Python
# 1
# > quit
# Session finished


# Task 3:
def save_text(filename: str, text: str) -> int:
    """
    Write text to a file and return the number of characters written.

    Args:
        filename (str): Filename to write to
        text (str): Text to write

    Returns:
        int: Number of characters written

    Requirements:
        - Open the file in text write mode with UTF-8 encoding.
        - Use try/finally, not with, for this exercise.
        - Close a successfully opened file even if write fails.
        - Do not hide OSError and do not return from finally.
        - Explain why opening the file before try is appropriate here.
    """
    # student implementation goes here


# Task 4:
def parse_tokens(raw: str) -> Result:
    """
    Split text into tokens; return a failure if there are none.

    Args:
        raw (str): Text to split

    Returns:
        Result: Tokens or an error message for empty text
    """
    # student implementation goes here


def filter_tokens(tokens: list[str]) -> Result:
    """
    Keep alphabetic tokens only; return a failure if none remain.

    Args:
        tokens (list[str]): Tokens to filter

    Returns:
        Result: Alphabetic tokens or an error message
    """
    # student implementation goes here


def count_tokens(tokens: list[str]) -> Result:
    """
    Return the number of remaining tokens.

    Args:
        tokens (list[str]): Tokens to count

    Returns:
        Result: Successful number of tokens
    """
    # student implementation goes here


def analyze_text(raw: str) -> Result:
    """
    Compose the three steps using explicit checks.

    Args:
        raw (str): Text to analyze

    Returns:
        Result: Number of alphabetic tokens or the first failure

    Requirements:
        - Split text into tokens.
        - Remove tokens containing non-alphabetic characters.
        - Count remaining tokens.
        - Return Result.FAIL with a meaningful message if parsing or filtering fails.
        - Use explicit status checks and return the original failed Result early.
    """
    # student implementation goes here


# analyze_text('hello world') -> Result.OK, data=2
# analyze_text('hello 123 world') -> Result.OK, data=2
# analyze_text('123 456') -> Result.FAIL, data='No alphabetic tokens'
# analyze_text('') -> Result.FAIL, data='Empty text'


# Task 5:
def get_token(tokens: list[str], index: int) -> str:
    """
    Return a token or raise a custom exception with context.

    Args:
        tokens (list[str]): Available tokens
        index (int): Requested index

    Returns:
        str: Requested token

    Requirements:
        - Define TokenIndexError with index and token_count attributes.
        - Reject negative indices and indices outside the list.
        - Raise TokenIndexError instead of reporting the error here.
        - Write a caller that catches TokenIndexError and prints both attributes.
    """
    # student implementation goes here


# Task 6:
def handle_console_errors(function: Callable[..., None]) -> Callable[..., int]:
    """
    Implement a decorator for a console entrypoint.

    Args:
        function (Callable[..., None]): Console entrypoint to decorate

    Returns:
        Callable[..., int]: Wrapped function returning an exit code

    Requirements:
        - Use functools.wraps and forward all arguments.
        - Call the original function exactly once.
        - Return 0 on success.
        - Catch ValueError: print the error and return 1.
        - Let KeyboardInterrupt and SystemExit propagate.
        - Print 'Console tool finished' using finally.
        - Let other exceptions propagate.
    """
    # student implementation goes here


# Apply @handle_console_errors after implementing it.
def run_console_tool(raw: str) -> None:
    """
    Convert a string to an integer and print it.

    Args:
        raw (str): String to convert

    Returns:
        None: None
    """
    print(int(raw))


# run_console_tool('42') -> 0
# run_console_tool('abc') -> 1


def main() -> None:
    """
    Module entrypoint
    """


if __name__ == "__main__":
    main()
