def fail(message: str) -> None:
    problem = ValueError(message)
    raise problem


try:
    fail("details")
except ValueError as caught:
    print(str(caught))
