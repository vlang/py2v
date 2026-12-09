def vowel_count(value: str) -> int:
    vowels = set("aeiouAEIOU")
    count = 0
    for ch in value:
        if ch in vowels:
            count += 1
    return count


def has_exact_letters(value: str) -> bool:
    return set(value) == set("aé🙂")


print(vowel_count("Hello"))
print(has_exact_letters("🙂éaa"))
print(has_exact_letters("éaaa"))
