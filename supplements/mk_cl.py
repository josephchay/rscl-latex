#!/usr/bin/env python3
"""Interactive cover-letter generator.

Asks for the details that change from one application to the next, fills them
into the LaTeX template embedded below (TEMPLATE) and compiles it with pdflatex
into cover-letter.pdf.

Usage:   python3 make_cover_letter.py
Needs:   Python 3.8+, pdflatex on PATH, and signature-cropped.png in the same
         folder as this script.
Output:  cover-letter.tex and cover-letter.pdf, in the same folder.
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JOB_NAME = "cover-letter"                 # -> cover-letter.tex / cover-letter.pdf
SIGNATURE_FILE = "signature-cropped.png"  # keep in sync with \signatureimage in TEMPLATE
PDFLATEX = shutil.which("pdflatex")

# What gets prompted for: (placeholder used in TEMPLATE, prompt label, default).
# A default of None makes the field required.
# To prompt for something else, add a row here and a <<PLACEHOLDER>> in TEMPLATE.
FIELDS = [
    ("SENDER_ROLE",       "Role / job title",  None),        # \senderrole
    ("COMPANY_NAME",      "Company name",      None),        # \companyname
    ("RECIPIENT_ADDRESS", "Recipient address", None),        # \recipientaddress
    ("RECIPIENT_CITY",    "Recipient city",    "Malaysia"),  # \recipientcity
]

# ---------------------------------------------------------------------------
# LaTeX template. Apart from the four <<PLACEHOLDER>> values it is the letter
# exactly as written.
# ---------------------------------------------------------------------------
TEMPLATE = r"""\documentclass[10pt,a4paper]{article}

% =========================================================
% PACKAGES
% =========================================================

\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\usepackage{microtype}

\usepackage[
    a4paper,
    top=15mm,
    bottom=15mm,
    left=20mm,
    right=20mm
]{geometry}

\usepackage{xcolor}
\usepackage{graphicx}
\usepackage{tabularx}
\usepackage{parskip}
\usepackage{setspace}
\usepackage{hyperref}

% =========================================================
% DOCUMENT CONFIGURATION
% =========================================================

\definecolor{textcolor}{HTML}{222222}
\definecolor{secondary}{HTML}{444444}

\hypersetup{
    colorlinks=true,
    urlcolor=textcolor,
    linkcolor=textcolor,
    pdfborder={0 0 0}
}

\renewcommand{\familydefault}{\sfdefault}

\setlength{\parindent}{0pt}
\setlength{\parskip}{0pt}

\setstretch{1.2}
\pagestyle{empty}

% =========================================================
% REUSABLE FORMATTING
% =========================================================

\newcommand{\smallgap}{\vspace{1mm}}
\newcommand{\paragraphgap}{\vspace{3mm}}
\newcommand{\sectiongap}{\vspace{5mm}}

\newcommand{\contacttext}[1]{
    {\small\color{secondary}#1}
}

\newcommand{\bodytext}[1]{
    #1\par
}

% =========================================================
% SENDER INFORMATION
% =========================================================

\newcommand{\sendername}{Joseph Chay}
\newcommand{\senderrole}{<<SENDER_ROLE>>}

\newcommand{\senderaddress}{15, Jalan Tar Timur 6}
\newcommand{\sendercity}{48000 Rawang, Selangor, Malaysia}
\newcommand{\senderphone}{+60 16 313 9132}
\newcommand{\senderemail}{josephemmanuelchay@gmail.com}

% =========================================================
% RECIPIENT INFORMATION
% =========================================================

\newcommand{\companyname}{<<COMPANY_NAME>>}
\newcommand{\recipientname}{Hiring Manager}
\newcommand{\recipientaddress}{<<RECIPIENT_ADDRESS>>}
\newcommand{\recipientcity}{<<RECIPIENT_CITY>>}

\newcommand{\recipientdetails}{
    \companyname\\
    \recipientname\\
    \recipientaddress\\
    \recipientcity
}

% =========================================================
% APPLICATION INFORMATION
% =========================================================

\newcommand{\jobtitle}{\senderrole}
\newcommand{\companyindustry}{providing top-notch tech solutions with data and strategy to elevate our client's customers' digital experience}

\newcommand{\applicationtitle}{
    % Application as \jobtitle\ at \companyname
    Application as \jobtitle
}

\newcommand{\salutation}{Dear Sir or Madam,}
\newcommand{\closing}{Sincerely,}

% =========================================================
% DATE CONFIGURATION
% =========================================================

\newcommand{\letterdate}{\today}

% =========================================================
% SIGNATURE CONFIGURATION
% =========================================================

\newcommand{\signatureimage}{signature-cropped.png}
\newcommand{\signaturewidth}{3cm}

% =========================================================
% DOCUMENT
% =========================================================

\begin{document}

% =========================================================
% HEADER
% =========================================================

\noindent
\begin{minipage}[t]{0.55\textwidth}

    \vspace{0pt}

    {\fontsize{21}{25}\selectfont
    \bfseries\color{textcolor}
    \sendername}

    \smallgap

    {\normalsize\color{secondary}
    \senderrole}

\end{minipage}%
\begin{minipage}[t]{0.45\textwidth}

    \vspace{2mm}
    \raggedleft

    \contacttext{
        \senderaddress\\
        \sendercity\\
        \senderphone\\
        \href{mailto:\senderemail}{\senderemail}

        \vspace{7mm}

        \letterdate
    }

\end{minipage}

% =========================================================
% RECIPIENT
% =========================================================

\vspace{19mm}

{\normalsize\color{textcolor}
    \recipientdetails
}

% =========================================================
% APPLICATION TITLE
% =========================================================

\vspace{14mm}

{\Large
\bfseries
\color{textcolor}
\applicationtitle
}

% =========================================================
% LETTER BODY
% =========================================================

\sectiongap

\salutation

\paragraphgap

\bodytext{
    I am writing to express my interest in the \jobtitle\ position
    % at \companyname, a company operating within the
    at \companyname,
    \companyindustry \ sector. With background experience in toolkit and
    automation scripting, alongside full-stack development
    across frontend and backend technologies, I am confident
    in my ability to contribute to your technical operations
    and development initiatives.
}

\paragraphgap

\bodytext{
    During my employment at IPS Software Sdn. Bhd., I mentored
    interns, contributed to responsive web and mobile applications
    for enterprise clients, and designed, modified, and maintained
    software applications. I also integrated third-party APIs and
    worked with RESTful services using Postman. Previously, during
    my cybersecurity internship at Spectrum Edge Sdn. Bhd.,
    I participated in security proof-of-concept projects, configured
    firewall rules and security policies, and developed Python
    scripts for Fortinet configuration conversions. These
    experiences strengthened my programming, problem-solving,
    and collaborative development capabilities.
}

\paragraphgap

\bodytext{
    Beyond technical design and development, 
    I also place considerable importance on workplace safety
    and responsible working practices. This is a value I take
    seriously both professionally and personally, shaped in
    part by my family's tradition with experience and commitment to the industry. 
}

\paragraphgap

\bodytext{
    I would welcome further correspondence to contribute my experience
    and dedication to \companyname. Thank you for your time and
    consideration. I look forward to discussing my application
    further.
}

% =========================================================
% SIGNATURE
% =========================================================

\vspace{11mm}

\closing

\vspace{5mm}

\includegraphics[
    width=\signaturewidth
]{\signatureimage}

\vspace{2mm}

{\normalsize
\bfseries
\color{textcolor}
\sendername
}

\end{document}
"""

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

# Characters LaTeX treats as special. Escaping typed input means something like
# "R&D Sdn Bhd" or "Unit #5-3" can't break the compile.
_LATEX_ESCAPES = str.maketrans({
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
})


def latex_escape(text):
    return text.translate(_LATEX_ESCAPES)


def ask(label, default=None):
    """Prompt until a non-empty value is typed, or accept the default on Enter."""
    hint = f" [{default}]" if default else ""
    while True:
        value = input(f"{label}{hint}: ").strip()
        if value:
            return value
        if default:
            return default
        print("  (required)")


def render(values):
    """Fill the placeholders in TEMPLATE with LaTeX-escaped values."""
    tex = TEMPLATE
    for key, value in values.items():
        tex = tex.replace(f"<<{key}>>", latex_escape(value))

    leftover = sorted(set(re.findall(r"<<[A-Z_]+>>", tex)))
    if leftover:
        sys.exit(f"TEMPLATE has placeholders with no matching FIELDS entry: {', '.join(leftover)}")

    header = "% Generated by make_cover_letter.py - edits here are overwritten on the next run.\n"
    return header + tex


def latex_errors(log_path):
    """Pull the '! ...' error blocks (up to the 'l.NN' source line) out of a pdflatex log."""
    try:
        lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    blocks = []
    for i, line in enumerate(lines):
        if line.startswith("!"):
            block = lines[i:i + 8]
            for j, text in enumerate(block):
                if text.startswith("l."):
                    block = block[:j + 1]
                    break
            blocks.append("\n".join(block))
    return "\n\n".join(blocks)


def compile_pdf(tex_path):
    """Run pdflatex on tex_path (one pass is enough: the letter has no cross-references)."""
    result = subprocess.run(
        [PDFLATEX, "-interaction=nonstopmode", "-halt-on-error", tex_path.name],
        cwd=BASE_DIR,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        errors="replace",
    )
    pdf_path = tex_path.with_suffix(".pdf")
    if result.returncode != 0 or not pdf_path.exists():
        log_path = tex_path.with_suffix(".log")
        details = latex_errors(log_path) or result.stdout[-1500:]
        sys.exit(f"\npdflatex failed:\n\n{details}\n\nFull log: {log_path}")
    return pdf_path


def main():
    if PDFLATEX is None:
        sys.exit("pdflatex was not found on PATH. Install TeX Live (Linux), MacTeX (macOS) or MiKTeX (Windows).")
    if not (BASE_DIR / SIGNATURE_FILE).is_file():
        sys.exit(f"Signature image not found: {BASE_DIR / SIGNATURE_FILE}")

    print("Cover letter generator (Ctrl+C to cancel)\n")
    values = {key: ask(label, default) for key, label, default in FIELDS}

    tex_path = BASE_DIR / f"{JOB_NAME}.tex"
    tex_path.write_text(render(values), encoding="utf-8")

    print("\nCompiling with pdflatex...")
    pdf_path = compile_pdf(tex_path)

    for ext in (".aux", ".log", ".out"):
        tex_path.with_suffix(ext).unlink(missing_ok=True)

    print(f"Done: {pdf_path}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        sys.exit("\nCancelled.")
        