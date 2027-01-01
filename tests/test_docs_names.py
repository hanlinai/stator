"""The documents use the product's name, Stator. The former name appears only where a document says what still
works under it, in the signature prefix (a protocol constant), and as the provider site's repository name."""
import pathlib
import re

ROOT = pathlib.Path(__file__).parent.parent
DOCS = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md")), *sorted((ROOT / "spec").glob("*.md"))]
KEEP = re.compile(r"trajrl-sn11|`trajrl-provider`|was TrajRL|[Ff]ormer")


def test_docs_say_stator():
    bad = [f"{p.relative_to(ROOT)}:{n}: {line}" for p in DOCS for n, line in enumerate(p.read_text().splitlines(), 1)
           if re.search(r"trajrl", line, re.I) and not KEEP.search(line)]
    assert not bad, "\n".join(bad)


def test_old_names_note_present():
    for p in [ROOT / "README.md", ROOT / "docs" / "validator.md"]:
        t = p.read_text()
        assert "was TrajRL" in t and "`TRAJRL_*`" in t and "provider.trajrl.com" in t, p.name


def test_prefix_is_called_a_constant():
    for p in [ROOT / "spec" / "statement-v1.md", ROOT / "docs" / "validator.md"]:
        assert "does not follow the product's name" in p.read_text(), p.name
