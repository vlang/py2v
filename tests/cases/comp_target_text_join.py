"""Strings from a generator over enumerate or zip that `join`, `min` or `max` read at once
are not a list, so the comprehension is still rewritten."""
words = ["it's", "a"]
marks = ["!", "?"]
print("-".join(w + m for w, m in zip(words, marks)))
print(min(w for i, w in enumerate(words)), max(w for i, w in enumerate(words)))
