def titled(text: str) -> str:
    return text.title()


class Book:
    def title(self) -> str:
        return "custom shelf"


class Volume:
    def title(self, extra: str) -> str:
        return extra


if __name__ == "__main__":
    print(titled("hELLO wORLD"))
    print(titled("they're ok"))
    print(titled("123abc DEF_ghi-jKl"))
    print(titled(""))
    print(titled("   "))
    print(titled("A"))
    print(titled("a"))
    book = Book()
    print(book.title())
    print(Volume().title("kept"))
