w = 0
print(f"{7:{w}}")
print(f"{7:>{w}}")
print(f'{"hello":*>{w}}')
w = 1
print(f"{1:0{w}d}")
w = 5
print(f"{7:{w}}|")
print(f"{7:>{w}}|")
print(f"{7:<{w}}|")
print(f"{'ab':*^{w}}|")
print(f"{42:0{w}d}|")
print(f"{'xyz':{w}}|")
print((True).bit_length(), (False).bit_length())
print((2).is_integer(), (True).is_integer())
