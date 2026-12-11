def run(a: float, b: float) -> None:
    try:
        print(a ** b)
    except ZeroDivisionError as error:
        print("caught", error)


run(2.0, -1.0)
run(0.0, -1.0)
