#!/usr/bin/env python3
from pathlib import Path
from re import compile as re_compile

BASE_DIR = Path(__file__).resolve().parent
JOURNAUX_DIR = BASE_DIR / "journaux"
NINJA_FILE = BASE_DIR / "build.ninja"
BUILD_DIR = BASE_DIR / "build"
JOURNAL_RE = re_compile(r"\d+_\w+")
JOURNAUX = sorted(
    filter(JOURNAL_RE.match, (e.parent.name for e in JOURNAUX_DIR.glob("*/main.ipynb")))
)


with NINJA_FILE.open("w") as f:
    f.write("""\
rule mkdir
    command = mkdir -p $out

rule nbconvert
    command = uv run jupyter nbconvert --execute --to markdown --output-dir=$output_dir --output=$output_name $in

""")
    f.writelines(f"build journaux/{journal}: mkdir\n" for journal in JOURNAUX)
    f.write("\n")
    f.writelines(
        f"""\
build build/{journal}/main.md: nbconvert journaux/{journal}/main.ipynb || journaux/{journal}
    output_dir = build/{journal}/
    output_name = main.md

"""
        for journal in JOURNAUX
    )
    f.write("build all: phony")

    f.writelines(f" build/{journal}/main.md" for journal in JOURNAUX)
    f.write("\ndefault all\n")
