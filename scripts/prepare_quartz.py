"""Stage a Quartz site with GitHub links to Bharat's bulk source notes."""

import os
import posixpath
import re
import shutil
import subprocess
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote


BULK_FOLDERS = {"Additional Documents", "Provisions", "Statutes"}
IGNORED_FOLDERS = {".obsidian", "private", "templates"}
GENERATED_NOTE = re.compile(r"-[0-9a-f]{12}\.md$")
WIKILINK = re.compile(r"(?<!\\)!?\[\[([^\[\]\n]+)\]\]")


def tracked_vault_paths():
    paths = subprocess.check_output(["git", "ls-files", "-z", "--", "vault/"])
    for name in paths.split(b"\0"):
        if name:
            path = PurePosixPath(os.fsdecode(name)).relative_to("vault")
            if not IGNORED_FOLDERS.intersection(path.parts[:-1]):
                yield path


def rewrite_links(markdown, source, bulk_notes, catalogue_indexes, github_base):
    def replace(match):
        target, _, alias = match[1].partition("|")
        name, _, heading = target.strip().partition("#")
        if not name:
            return match[0]
        name = unquote(name).removeprefix("/").removesuffix(".md")
        relative = posixpath.normpath(posixpath.join(source.parent.as_posix(), name))
        note = bulk_notes.get(name) or bulk_notes.get(relative)
        if note is None:
            if name in catalogue_indexes and not target.lstrip().startswith("/"):
                # Quartz can otherwise resolve Folder/Index to a note named Folder.
                return match[0].replace("[[", "[[/", 1)
            return match[0]
        url = github_base + quote(note.as_posix())
        if heading and not heading.startswith("^"):
            anchor = re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")
            if anchor:
                url += "#" + quote(anchor)
        label = alias or PurePosixPath(name).name
        label = label.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")
        return f"[{label}]({url})"

    return WIKILINK.sub(replace, markdown)


def main():
    output = Path(sys.argv[1])
    repository = os.environ["GITHUB_REPOSITORY"]
    branch = os.environ["GITHUB_REF_NAME"]
    github_base = f"https://github.com/{repository}/blob/{quote(branch, safe='')}/vault/"
    paths = list(tracked_vault_paths())
    bulk_notes = {
        path.with_suffix("").as_posix(): path
        for path in paths
        if path.parts[0] in BULK_FOLDERS and GENERATED_NOTE.search(path.name)
    }
    bulk_paths = set(bulk_notes.values())
    catalogue_indexes = {
        path.with_suffix("").as_posix()
        for path in paths
        if len(path.parts) > 1 and path.name.lower() == "index.md"
    }

    output.mkdir()
    published = 0
    for path in paths:
        source = Path("vault") / path
        if path in bulk_paths or path.parts[:2] == ("Legal Network", "Nodes") or source.is_symlink():
            continue
        target = output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix.lower() == ".md":
            markdown = source.read_text(encoding="utf-8")
            markdown = rewrite_links(markdown, path, bulk_notes, catalogue_indexes, github_base)
            target.write_text(markdown, encoding="utf-8")
            published += 1
        else:
            shutil.copyfile(source, target)

    homepage = output / "index.md"
    if not homepage.exists():
        markdown = (output / "Home.md").read_text(encoding="utf-8")
        if not markdown.startswith("---\n"):
            markdown = "---\ntitle: Bharat — Legal knowledge vault\n---\n\n" + markdown
        if "https://crash0v3rrid3.github.io/Bharat/legal-network/" not in markdown:
            markdown = markdown.replace("# Bharat — Legal knowledge vault", "# Bharat — Legal knowledge vault\n\n[**Explore the interactive Legal Network**](https://crash0v3rrid3.github.io/Bharat/legal-network/) — searchable named legal entities and typed legal relationships.", 1)
        markdown += (
            "\n\nBulk statutory texts and provision records open on GitHub from their catalogue entries.\n"
        )
        homepage.write_text(markdown, encoding="utf-8")

    print(f"Staged {published:,} vault notes. Linked {len(bulk_notes):,} bulk source notes to GitHub.")


if __name__ == "__main__":
    main()
