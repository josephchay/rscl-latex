#!/usr/bin/env python3
r"""Fill in a LaTeX cover-letter template from terminal prompts and compile it with pdflatex.

The LaTeX file is expected one directory above this script. You are asked which
.tex file to use, then for the values below. The .tex file is never modified:
your answers replace the contents of these \newcommand definitions in a
temporary copy, which is then compiled:

    \senderrole   \companyname   \recipientaddress   \recipientcity

Usage:
    python make_cover_letter.py                              # asks which .tex file to use
    python make_cover_letter.py ../other.tex -o letter.pdf   # skips that question
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# (macro name, prompt label). Add a row to prompt for another \newcommand, e.g.
# ("recipientname", "Recipient name") or ("companyindustry", "Company description").
FIELDS = [
    ("senderrole", "Role / job title"),
    ("companyname", "Company name"),
    ("recipientaddress", "Recipient address"),
    ("recipientcity", "Recipient city"),
]

# The LaTeX file lives one directory above this script.
TEMPLATE_DIR = Path(__file__).resolve().parent.parent
PREFERRED_TEMPLATE = "cover-letter.tex"  # listed first (and the default) when present
DEFAULT_OUTPUT_NAME = "cover-letter.pdf"

LATEX_SPECIAL = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def latex_escape(text: str) -> str:
    """Make plain text safe to put inside a LaTeX macro (e.g. 'R&D' -> 'R\\&D')."""
    return "".join(LATEX_SPECIAL.get(ch, ch) for ch in text)


def find_macro_body(tex: str, name: str) -> tuple[int, int]:
    r"""Return (start, end) offsets of the text inside the braces of \newcommand{\name}{...}."""
    opener = re.compile(
        # '^' plus optional indentation only, so commented-out definitions are ignored
        r"^[ \t]*\\(?:re)?newcommand\*?\s*\{\\" + re.escape(name) + r"\}\s*\{",
        re.MULTILINE,
    )
    match = opener.search(tex)
    if match is None:
        raise ValueError(f"\\newcommand{{\\{name}}} was not found")

    start = i = match.end()
    depth = 1
    while i < len(tex):
        ch = tex[i]
        if ch == "\\":  # skip escaped characters such as \{ \} \% \\
            i += 2
        elif ch == "%":  # skip LaTeX comments
            newline = tex.find("\n", i)
            i = len(tex) if newline == -1 else newline + 1
        else:
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return start, i
            i += 1
    raise ValueError(f"Unbalanced braces in the definition of \\{name}")


def get_macro(tex: str, name: str) -> str:
    start, end = find_macro_body(tex, name)
    return tex[start:end].strip()


def set_macro(tex: str, name: str, latex_value: str) -> str:
    # Slicing (not re.sub) so backslashes in the value are never treated as escapes.
    start, end = find_macro_body(tex, name)
    return tex[:start] + latex_value + tex[end:]


def find_templates() -> list[Path]:
    """The .tex files in TEMPLATE_DIR, with PREFERRED_TEMPLATE first."""
    files = [p for p in TEMPLATE_DIR.glob("*.tex") if p.is_file()]
    return sorted(files, key=lambda p: (p.name != PREFERRED_TEMPLATE, p.name.lower()))


def resolve_template(answer: str, candidates: list[Path]) -> Path | None:
    """Turn what was typed (a list number, a file name or a path) into an existing file."""
    if answer.isdigit() and 1 <= int(answer) <= len(candidates):
        return candidates[int(answer) - 1]
    typed = Path(answer).expanduser()
    if len(typed.parts) == 1:  # a bare name is looked up in TEMPLATE_DIR
        typed = TEMPLATE_DIR / typed
    # typing the name without ".tex" works too
    for path in (typed, typed.parent / (typed.name + ".tex")):
        if path.is_file():
            return path.resolve()
    return None


def choose_template() -> Path:
    """Ask which LaTeX file to use: a list number, a file name or a path."""
    candidates = find_templates()
    if len(candidates) > 1:
        print(f"LaTeX files in {TEMPLATE_DIR}:")
        for number, path in enumerate(candidates, start=1):
            print(f"  {number}) {path.name}")
        label, hint = "LaTeX file (number or name)", " [1]"
    elif candidates:
        label, hint = "LaTeX file", f" [{candidates[0].name}]"
    else:
        print(f"No .tex files found in {TEMPLATE_DIR}.")
        label, hint = "LaTeX file (name or path)", ""

    while True:
        answer = input(f"{label}{hint}: ").strip().strip("'\"")
        if not answer:
            if candidates:
                return candidates[0]
            print("  Please enter a file name or path.")
            continue
        found = resolve_template(answer, candidates)
        if found is not None:
            return found
        print(f"  Could not find '{answer}'.")


def ask(label: str, default: str) -> str | None:
    """Prompt once. Returns the typed text, or None to keep the template's value."""
    hint = f" [{default}]" if default else ""
    while True:
        answer = input(f"{label}{hint}: ").strip()
        if answer:
            return answer
        if default:
            return None
        print("  This field is required.")


def summarize_errors(log_text: str) -> str:
    """Pull the LaTeX error message(s) out of a pdflatex log."""
    lines = log_text.splitlines()
    errors = []
    for i, line in enumerate(lines):
        if line.startswith("!") and not line.startswith("!  ==>"):
            chunk = []
            for text in lines[i : i + 6]:
                if not text.strip():  # an error message ends at the first blank line
                    break
                chunk.append(text)
            errors.append("\n".join(chunk))
    return "\n\n".join(errors[:3]) or "\n".join(lines[-15:])


def compile_pdf(tex_source: str, template_dir: Path, pdf_path: Path) -> None:
    """Compile tex_source with pdflatex and move the resulting PDF to pdf_path.

    pdflatex runs with the template's folder as its working directory, so
    relative files (such as signature-cropped.png) resolve exactly as they do
    when you compile the template itself. All build files (.aux, .log, ...) go
    into a throw-away subfolder that is deleted afterwards.
    """
    build_dir = Path(tempfile.mkdtemp(prefix="build_", dir=template_dir))
    try:
        (build_dir / "letter.tex").write_text(tex_source, encoding="utf-8")
        result = subprocess.run(
            [
                "pdflatex",
                "-interaction=nonstopmode",
                "-halt-on-error",
                f"-output-directory={build_dir.name}",
                f"{build_dir.name}/letter.tex",
            ],
            cwd=template_dir,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            errors="replace",
        )
        built_pdf = build_dir / "letter.pdf"
        if result.returncode != 0 or not built_pdf.exists():
            log = build_dir / "letter.log"
            log_text = (
                log.read_text(encoding="utf-8", errors="replace")
                if log.exists()
                else result.stdout
            )
            raise RuntimeError(summarize_errors(log_text))
        pdf_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(built_pdf), str(pdf_path))
    finally:
        shutil.rmtree(build_dir, ignore_errors=True)


def fail(message: str) -> int:
    print(message, file=sys.stderr)
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "template",
        nargs="?",
        type=Path,
        help="LaTeX file to use; if omitted you are asked to choose one",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help=f"output PDF (default: {DEFAULT_OUTPUT_NAME} next to the LaTeX file)",
    )
    args = parser.parse_args()

    if shutil.which("pdflatex") is None:
        return fail(
            "pdflatex was not found. Install a TeX distribution "
            "(TeX Live, MacTeX or MiKTeX) and make sure it is on your PATH."
        )

    template = None
    if args.template:
        template = args.template.expanduser().resolve()
        if not template.is_file():
            return fail(f"LaTeX file not found: {template}")

    print("Cover letter generator - press Enter to keep the value shown in [brackets].\n")
    try:
        if template is None:
            template = choose_template()
        print(f"Using: {template}\n")

        tex = template.read_text(encoding="utf-8")
        try:
            defaults = {macro: get_macro(tex, macro) for macro, _ in FIELDS}
        except ValueError as err:
            return fail(f"{template.name}: {err}")

        for macro, label in FIELDS:
            answer = ask(label, defaults[macro])
            if answer is not None:
                tex = set_macro(tex, macro, latex_escape(answer))
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled.")
        return 1

    output = (args.output or template.with_name(DEFAULT_OUTPUT_NAME)).expanduser().resolve()

    print("\nRunning pdflatex ...")
    try:
        compile_pdf(tex, template.parent, output)
    except RuntimeError as err:
        return fail(f"pdflatex failed:\n\n{err}")

    print(f"Done: {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
