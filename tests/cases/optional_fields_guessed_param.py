from __future__ import annotations


class Tree:
    def __init__(self, key: int, left: Tree | None = None, right: Tree | None = None) -> None:
        self.key = key
        self.left = left
        self.right = right


class Walker:
    def __init__(self, root: Tree) -> None:
        self.root = root
        self.seen = 0

    def depth(self, node: Tree | None) -> int:
        if node is None:
            return 0
        self.seen += 1
        return 1 + max(self.depth(node.left), self.depth(node.right))

    def keys(self, node: Tree | None) -> str:
        if node is None:
            return ""
        return self.keys(node.left) + str(node.key) + self.keys(node.right)


def main() -> None:
    leaf = Tree(1)
    three = Tree(3)
    two = Tree(2, leaf, three)
    seven = Tree(7)
    six = Tree(6, None, seven)
    root = Tree(4, two, six)
    walker = Walker(root)
    print(walker.depth(walker.root), walker.seen, walker.keys(root))
    print(root.left.left is leaf, root.right.left is None, walker.root is root)
    leaf.key = 0
    root.right.left = Tree(5)
    print(walker.keys(walker.root), root.left.right.right is None)
    walker.root = root.right
    print(walker.keys(walker.root), walker.depth(walker.root))


main()
