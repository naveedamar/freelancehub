"""Static sanity checks, independent of the framework runtime."""
import re
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]


class Sources(TestCase):
    def test_template_references(self):
        for file in (ROOT / "templates").rglob("*.html"):
            for tag, name in re.findall(r"""{%\s*(include|extends|static)\s+["']([^"']+)""", file.read_text()):
                directory = "static" if tag == "static" else "templates"
                self.assertTrue((ROOT / directory / name).is_file(), (file, name))

    def test_template_blocks(self):
        for file in (ROOT / "templates").rglob("*.html"):
            stack = []
            for tag in re.findall(r"{%\s*(\w+)", file.read_text()):
                if tag in ("block", "for", "if", "with"):
                    stack.append(tag)
                if tag.startswith("end"):
                    self.assertEqual(stack.pop(), tag[3:], file)
            self.assertEqual(stack, [], file)

    def test_post_forms(self):
        for file in (ROOT / "templates").rglob("*.html"):
            for form in re.findall(r'<form[^>]*method="post".*?</form>', file.read_text(), re.S):
                self.assertIn("{% csrf_token %}", form, file)

    def test_initial_migration_field_definitions(self):
        import ast
        for path in ROOT.glob("*/migrations/0001_initial.py"):
            classes = ast.parse((path.parents[1] / "models.py").read_text())
            expected = {}
            for model in classes.body:
                if isinstance(model, ast.ClassDef):
                    expected[model.name] = {node.targets[0].id: ast.dump(node.value)
                                            for node in model.body if isinstance(node, ast.Assign)}
            actual = {}
            for node in ast.walk(ast.parse(path.read_text())):
                if isinstance(node, ast.Call) and getattr(node.func, "attr", None) == "CreateModel":
                    kwargs = {k.arg: k.value for k in node.keywords}
                    actual[kwargs["name"].value] = {
                        name.value: ast.dump(field) for name, field in
                        (pair.elts for pair in kwargs["fields"].elts) if name.value != "id"}
            self.assertEqual(expected, actual, path)

    def test_local_document_links(self):
        for path in [ROOT / "README.md", *(ROOT / "docs").glob("*.md")]:
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text()):
                if "://" not in link:
                    self.assertTrue((path.parent / link).is_file(), (path, link))
