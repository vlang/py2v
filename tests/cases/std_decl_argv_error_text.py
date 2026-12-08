import sys

if len(sys.argv) > 1:
    try:
        print(int(sys.argv[1]))
    except ValueError as error:
        print(str(error))
else:
    print("no argument")
