"""A list of strings made by a comprehension over enumerate or zip keeps master's emission: V
shows a list of strings with its own quotes, so `["'"]` would print as `[''']`."""
words = ["it's", "a"]
marks = ["!", "?"]
print([w for i, w in enumerate(words)])
print([w + m for w, m in zip(words, marks)])
