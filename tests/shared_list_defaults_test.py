"""Check when a definition and all of its callers can share one list."""

import ast
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "frontend"))
import ast_dump


class SharedListDefaultTest(unittest.TestCase):
    source = "def f(items: list[int] = [0]):\n    items.append(1)\n\nf()\n"

    def test_binding_and_call_guards(self):
        source = self.source
        for text in (
            "@decorator\n" + source,
            "from names import *\n" + source,
            "list = replacement\n" + source,
            "int = replacement\n" + source,
            "f()\n" + source,
            source + "save = f\n",
            source + "f = replacement\n",
            source + "f(*values)\n",
            source + "f(**values)\n",
            source + "f(other=[])\n",
            source + "def g():\n    f()\n",
            source + "for i in range(2):\n    f()\n",
            source + "later = lambda: f()\n",
            source + "print(f.__defaults__)\n",
            source.replace("[0]", "[make()]"),
            source.replace("[0]", "[False]"),
            source.replace("[0]", "[2147483648]"),
            source.replace("list[int]", "list[str]"),
            source.replace(": list[int]", ""),
            source.replace("def f(", "def f(*, "),
            source.replace("def f(", "async def f("),
        ):
            with self.subTest(text=text):
                tree = ast.parse(text)
                table = ast_dump._resolve_bindings(tree)
                self.assertIsNotNone(table)
                before = ast.dump(tree, include_attributes=True)
                self.assertFalse(ast_dump._share_list_defaults(tree, table))
                self.assertEqual(ast.dump(tree, include_attributes=True), before)

    def test_default_is_bound_once(self):
        tree = ast.parse(self.source + "f()\n")
        table = ast_dump._resolve_bindings(tree)
        self.assertIsNotNone(table)
        self.assertTrue(ast_dump._share_list_defaults(tree, table))
        fn, definition, first, second = tree.body
        self.assertFalse(fn.args.defaults)
        self.assertEqual(first.value.args[0].id, definition.target.id)
        self.assertEqual(second.value.args[0].id, definition.target.id)
        compile(tree, "shared_list", "exec")


if __name__ == "__main__":
    unittest.main()
