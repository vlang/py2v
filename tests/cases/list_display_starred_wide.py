"""A starred display of a list V holds as `[]i64` (an unannotated display of an int beyond 32
bits) keeps that storage type, written at first or after a rebinding."""
a = [9223372036854775807]
print([*a, 2])
b = [-9223372036854775807, 1]
print([*b, 2])
c = [0x7fffffffffffffff]
print([*c, 2])
a = [2, 3]
print([*a, 2])
