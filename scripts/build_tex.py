#!/usr/bin/env python3
"""Gera contents.tex e codebook.tex automaticamente a partir da pasta code/."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
CODE_DIR = ROOT_DIR / "code"
TEMPLATE_FILE = ROOT_DIR / "template.tex"
CONFIG_FILE = ROOT_DIR / "config.json"
CONTENTS_FILE = ROOT_DIR / "contents.tex"
OUTPUT_TEX_FILE = ROOT_DIR / "codebook.tex"

# Extensões suportadas -> lexer do Pygments (minted)
LANGUAGE_MAP: dict[str, str] = {
    ".cpp": "cpp",
    ".cc": "cpp",
    ".cxx": "cpp",
    ".hpp": "cpp",
    ".h": "cpp",
    ".c": "c",
    ".py": "python",
    ".java": "java",
    ".rs": "rust",
    ".go": "go",
    ".sh": "bash",
    ".bash": "bash",
    ".vim": "vim",
}

COMMENT_PREFIXES: dict[str, tuple[str, ...]] = {
    ".cpp": ("//",),
    ".cc": ("//",),
    ".cxx": ("//",),
    ".hpp": ("//",),
    ".h": ("//",),
    ".c": ("//",),
    ".java": ("//",),
    ".rs": ("//",),
    ".go": ("//",),
    ".py": ("#",),
    ".sh": ("#",),
    ".bash": ("#",),
    ".vim": ('"',),
    ".tex": ("%",),
}

META_ALIASES: dict[str, str] = {
    "title": "title",
    "titulo": "title",
    "título": "title",
    "desc": "desc",
    "description": "desc",
    "descricao": "desc",
    "descrição": "desc",
    "time": "time",
    "tempo": "time",
    "complexity": "time",
    "complexidade": "time",
    "space": "space",
    "espaco": "space",
    "espaço": "space",
    "memory": "space",
    "memoria": "space",
    "memória": "space",
    "note": "note",
    "nota": "note",
    "usage": "note",
    "uso": "note",
}

DEFAULT_CONFIG = {
    "title": "Codebook — Programação Competitiva",
    "subtitle": "Referência de Algoritmos e Estruturas de Dados",
    "author": "",
    "columns": 2,
    "show_toc": True,
    "show_hash": True,
    "minted_style": "friendly",
    "section_names": {},
}

PREFIX_RE = re.compile(r"^\d+[\s._-]+")
INLINE_MATH_RE = re.compile(r"(\$[^$\n]+\$)")


@dataclass
class FileEntry:
    path: Path
    title: str
    desc: str
    time: str
    space: str
    note: str
    code_start_line: int
    code_hash: str
    line_count: int
    language: str | None  # None para arquivos .tex


def load_config(config_path: Path) -> dict:
    config = dict(DEFAULT_CONFIG)
    if config_path.exists():
        user_cfg = json.loads(config_path.read_text(encoding="utf-8"))
        config.update(user_cfg)
    return config


def strip_numeric_prefix(name: str) -> str:
    cleaned = PREFIX_RE.sub("", name)
    return cleaned if cleaned else name


def format_title(name: str, overrides: dict[str, str] | None = None) -> str:
    base = strip_numeric_prefix(name)
    if overrides:
        key = base.lower()
        if key in overrides:
            return overrides[key]
        if name.lower() in overrides:
            return overrides[name.lower()]
    return base.replace("_", " ").replace("-", " ").title()


def escape_latex_plain(text: str) -> str:
    replacements = {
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
    return "".join(replacements.get(ch, ch) for ch in text)


def escape_latex_preserve_math(text: str) -> str:
    """Escapa caracteres especiais do LaTeX preservando trechos inline $...$."""
    parts = INLINE_MATH_RE.split(text)
    result = []
    for part in parts:
        if len(part) >= 2 and part.startswith("$") and part.endswith("$"):
            result.append(part)
        else:
            result.append(escape_latex_plain(part))
    return "".join(result)


def compute_code_hash(code_lines: list[str], suffix: str) -> str:
    """Calcula hash curto (6 chars) do código sem comentários de linha e sem espaços."""
    prefixes = COMMENT_PREFIXES.get(suffix, ("//",))
    stripped_chunks = []
    for line in code_lines:
        clean = line
        for prefix in prefixes:
            if prefix in clean:
                # Remoção simples de comentário de linha fora de strings comuns
                idx = clean.find(prefix)
                if idx != -1 and "://" not in clean[: idx + 3]:
                    clean = clean[:idx]
        stripped_chunks.append(clean)
    normalized = re.sub(r"\s+", "", "".join(stripped_chunks))
    return hashlib.md5(normalized.encode("utf-8")).hexdigest()[:6]


def parse_file(file_path: Path) -> FileEntry | None:
    raw_text = file_path.read_text(encoding="utf-8")
    lines = raw_text.splitlines()
    if not any(line.strip() for line in lines):
        return None

    suffix = file_path.suffix.lower()
    prefixes = COMMENT_PREFIXES.get(suffix, ("//", "#"))
    meta: dict[str, str] = {}

    idx = 0
    saw_meta = False
    while idx < len(lines):
        stripped = lines[idx].strip()
        if not stripped:
            if saw_meta:
                idx += 1
                continue
            break

        matched_prefix = next((p for p in prefixes if stripped.startswith(p)), None)
        if not matched_prefix:
            break

        body = stripped[len(matched_prefix) :].strip()
        if ":" not in body:
            break

        raw_key, raw_val = body.split(":", 1)
        canonical_key = META_ALIASES.get(raw_key.strip().lower())
        if not canonical_key:
            break

        val = raw_val.strip()
        if canonical_key in meta and val:
            meta[canonical_key] = f"{meta[canonical_key]} {val}"
        elif val:
            meta[canonical_key] = val

        saw_meta = True
        idx += 1

    # Pula linhas em branco logo após o bloco de metadados
    while saw_meta and idx < len(lines) and not lines[idx].strip():
        idx += 1

    code_start_line = idx + 1 if saw_meta and idx < len(lines) else 1
    code_body_lines = lines[code_start_line - 1 :]

    title = meta.get("title") or format_title(file_path.stem)
    language = None if suffix == ".tex" else LANGUAGE_MAP[suffix]
    code_hash = "" if suffix == ".tex" else compute_code_hash(code_body_lines, suffix)

    return FileEntry(
        path=file_path,
        title=title,
        desc=meta.get("desc", ""),
        time=meta.get("time", ""),
        space=meta.get("space", ""),
        note=meta.get("note", ""),
        code_start_line=code_start_line,
        code_hash=code_hash,
        line_count=len(code_body_lines),
        language=language,
    )


def is_ignored(path: Path) -> bool:
    return path.name.startswith(".") or path.name.startswith("_")


def is_supported_file(path: Path) -> bool:
    if not path.is_file() or is_ignored(path):
        return False
    suffix = path.suffix.lower()
    return suffix in LANGUAGE_MAP or suffix == ".tex"


def render_entry(entry: FileEntry, root_dir: Path, show_hash: bool, heading_cmd: str) -> list[str]:
    rel_path = entry.path.relative_to(root_dir).as_posix()
    out = [f"\\{heading_cmd}{{{escape_latex_preserve_math(entry.title)}}}"]

    desc = escape_latex_preserve_math(entry.desc)
    time_c = escape_latex_preserve_math(entry.time)
    space_c = escape_latex_preserve_math(entry.space)
    note = escape_latex_preserve_math(entry.note)
    code_hash = entry.code_hash if show_hash else ""

    if any((desc, time_c, space_c, note, code_hash)):
        out.append(f"\\codebookMeta{{{desc}}}{{{time_c}}}{{{space_c}}}{{{note}}}{{{code_hash}}}")

    if entry.language is None:
        out.append(f"\\input{{{rel_path}}}")
    else:
        opts = []
        if entry.code_start_line > 1:
            opts.append(f"firstline={entry.code_start_line}")
            opts.append("firstnumber=1")
        opt_str = f"[{', '.join(opts)}]" if opts else ""
        out.append(f"\\inputminted{opt_str}{{{entry.language}}}{{{rel_path}}}")

    out.append("")
    return out


def build_contents(code_dir: Path, root_dir: Path, config: dict) -> tuple[str, dict[str, int]]:
    if not code_dir.exists():
        raise FileNotFoundError(f"Diretório de códigos não encontrado: {code_dir}")

    section_overrides = {
        k.lower(): v for k, v in config.get("section_names", {}).items()
    }
    show_hash = bool(config.get("show_hash", True))

    tex_lines: list[str] = [
        "% Arquivo gerado automaticamente por scripts/build_tex.py — não edite manualmente.",
        "",
    ]
    stats = {"sections": 0, "files": 0, "lines": 0}

    folders = sorted(
        (p for p in code_dir.iterdir() if p.is_dir() and not is_ignored(p)),
        key=lambda p: p.name.lower(),
    )

    for folder in folders:
        direct_files = sorted(
            (p for p in folder.iterdir() if is_supported_file(p)),
            key=lambda p: p.name.lower(),
        )
        subfolders = sorted(
            (p for p in folder.iterdir() if p.is_dir() and not is_ignored(p)),
            key=lambda p: p.name.lower(),
        )

        section_block: list[str] = []
        for file_path in direct_files:
            entry = parse_file(file_path)
            if entry is None:
                continue
            section_block.extend(render_entry(entry, root_dir, show_hash, "subsection"))
            stats["files"] += 1
            stats["lines"] += entry.line_count

        for subfolder in subfolders:
            sub_files = sorted(
                (p for p in subfolder.iterdir() if is_supported_file(p)),
                key=lambda p: p.name.lower(),
            )
            sub_entries = [e for f in sub_files if (e := parse_file(f)) is not None]
            if not sub_entries:
                continue
            sub_title = format_title(subfolder.name, section_overrides)
            section_block.append(f"\\subsection{{{escape_latex_preserve_math(sub_title)}}}")
            for entry in sub_entries:
                section_block.extend(render_entry(entry, root_dir, show_hash, "subsubsection"))
                stats["files"] += 1
                stats["lines"] += entry.line_count

        if section_block:
            sec_title = format_title(folder.name, section_overrides)
            tex_lines.append(f"\\section{{{escape_latex_preserve_math(sec_title)}}}")
            tex_lines.extend(section_block)
            stats["sections"] += 1

    return "\n".join(tex_lines).rstrip() + "\n", stats


def build_codebook_tex(template_path: Path, config: dict, contents_filename: str) -> str:
    template = template_path.read_text(encoding="utf-8")

    today = dt.date.today().strftime("%d/%m/%Y")
    columns = max(1, min(4, int(config.get("columns", 2))))
    show_toc = "\\codebookShowToctrue" if config.get("show_toc", True) else "\\codebookShowTocfalse"
    minted_style = str(config.get("minted_style", "friendly")).strip() or "friendly"

    config_block = "\n".join(
        [
            f"\\newcommand{{\\codebookTitle}}{{{escape_latex_preserve_math(str(config.get('title', '')))}}}",
            f"\\newcommand{{\\codebookSubtitle}}{{{escape_latex_preserve_math(str(config.get('subtitle', '')))}}}",
            f"\\newcommand{{\\codebookAuthor}}{{{escape_latex_preserve_math(str(config.get('author', '')))}}}",
            f"\\newcommand{{\\codebookDate}}{{{today}}}",
            f"\\newcommand{{\\codebookColumns}}{{{columns}}}",
            "\\newif\\ifcodebookShowToc",
            show_toc,
            f"\\usemintedstyle{{{minted_style}}}",
        ]
    )

    output = template.replace("%%CODEBOOK_CONFIG%%", config_block)
    output = output.replace("%%CODEBOOK_CONTENT%%", f"\\input{{{contents_filename}}}")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera os arquivos .tex do codebook.")
    parser.add_argument("--code-dir", type=Path, default=CODE_DIR)
    parser.add_argument("--template", type=Path, default=TEMPLATE_FILE)
    parser.add_argument("--config", type=Path, default=CONFIG_FILE)
    parser.add_argument("--contents-out", type=Path, default=CONTENTS_FILE)
    parser.add_argument("--output", type=Path, default=OUTPUT_TEX_FILE)
    parser.add_argument("--stats-out", type=Path, default=None, help="Arquivo opcional JSON com estatísticas do build.")
    args = parser.parse_args()

    config = load_config(args.config)
    contents_tex, stats = build_contents(args.code_dir, ROOT_DIR, config)
    args.contents_out.write_text(contents_tex, encoding="utf-8")

    codebook_tex = build_codebook_tex(args.template, config, args.contents_out.name)
    args.output.write_text(codebook_tex, encoding="utf-8")

    if args.stats_out is not None:
        args.stats_out.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        f"Gerado {args.contents_out.name} e {args.output.name} com sucesso! "
        f"({stats['sections']} seções, {stats['files']} algoritmos, {stats['lines']} linhas)"
    )


if __name__ == "__main__":
    main()
