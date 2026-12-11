class Flag:
    def __len__(self):
        return True


print(len(Flag()), len(Flag()) + 1)
