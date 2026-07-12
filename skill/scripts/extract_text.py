#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
extract_text.py — 简历 / JD 文件提取脚本（Skill 确定性交付层）

把用户上传的简历或 JD 文件转成纯文本，供 Agent（AI 推理层）消费。
AI 的原生价值（语义匹配 / STAR 重构 / 性格适配）不在此脚本内，脚本只做
"把二进制或富文本文件变成文本" 这一件确定性工程活。

支持的格式：
  - 纯文本类（标准库直读，无需外部依赖）：
      .txt .md .markdown .json .csv .tsv .html .htm .log .yaml .yml .text
  - PDF：  依赖 pypdf（首次使用时自动安装到受管 Python）
  - DOCX： 依赖 python-docx（首次使用时自动安装到受管 Python）

设计原则：
  - 仅用标准库 + 两个可选依赖，不依赖任何外部服务 / CDN。
  - 自动安装失败时优雅降级：打印明确提示，让 Agent 改用原生 Read 工具读取。
  - 文本统一以 UTF-8 输出；同时写文件时落盘为 UTF-8。

用法：
  python scripts/extract_text.py --input resume.pdf
  python scripts/extract_text.py --input jd.docx --output jd.txt
  python scripts/extract_text.py --input resume.md --output resume.txt
  python scripts/extract_text.py --list-formats
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import subprocess
import sys
import traceback

# 纯文本类扩展名 -> 读取方式
TEXT_EXTS = {
    ".txt", ".text", ".md", ".markdown", ".json", ".csv", ".tsv",
    ".html", ".htm", ".log", ".yaml", ".yml",
}

ENCODINGS_TO_TRY = ["utf-8", "utf-8-sig", "gbk", "gb18030", "latin-1"]


def _ensure(pkg: str) -> None:
    """尝试把缺失的可选依赖安装进当前（受管）Python。失败则抛异常。"""
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", pkg],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(
            f"无法自动安装依赖 {pkg!r}（可能无网络）。\n"
            f"请改用 Agent 的原生 Read 工具读取该文件，或手动执行：\n"
            f"  {sys.executable} -m pip install {pkg}\n原始错误：{exc}"
        ) from exc


def _read_text_file(path: str) -> str:
    """通用文本读取：依次尝试多种编码，兼容 Windows 记事本 GBK。"""
    raw = open(path, "rb").read()
    for enc in ENCODINGS_TO_TRY:
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    # 最后兜底用 latin-1（不会抛错，但可能乱码，已尽力）
    return raw.decode("latin-1")


def _read_csv_text(path: str) -> str:
    """CSV/TSV 转可读文本（保留表头与每行内容）。"""
    text = _read_text_file(path)
    delim = "\t" if path.lower().endswith(".tsv") else ","
    reader = csv.reader(io.StringIO(text), delimiter=delim)
    lines = []
    for row in reader:
        lines.append(" | ".join(cell.strip() for cell in row))
    return "\n".join(lines)


def _extract_pdf(path: str) -> str:
    try:
        import pypdf  # type: ignore
    except ImportError:
        _ensure("pypdf")
        import pypdf  # type: ignore
    from pypdf import PdfReader  # type: ignore

    reader = PdfReader(path)
    chunks = []
    for i, page in enumerate(reader.pages, 1):
        t = page.extract_text() or ""
        if t.strip():
            chunks.append(f"--- 第 {i} 页 ---\n{t}")
    full = "\n".join(chunks).strip()
    if not full:
        raise RuntimeError(
            "该 PDF 未包含可提取的文字层（可能是扫描件 / 图片型 PDF）。\n"
            "请改用 Agent 的原生 Read 工具读取（支持 PDF 视觉识别），"
            "或先转为 .docx/.txt 再上传。"
        )
    return full


def _extract_docx(path: str) -> str:
    try:
        import docx  # type: ignore
    except ImportError:
        _ensure("python-docx")
        import docx  # type: ignore
    document = docx.Document(path)
    parts: list[str] = []
    for p in document.paragraphs:
        if p.text and p.text.strip():
            parts.append(p.text)
    # 表格内容也纳入（简历里常见技能矩阵 / 项目表）
    for table in document.tables:
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells if c.text and c.text.strip()]
            if cells:
                parts.append(" | ".join(cells))
    full = "\n".join(parts).strip()
    if not full:
        raise RuntimeError("该 .docx 未提取到文本，请检查文件是否损坏，或改用 Read 工具读取。")
    return full


def extract(path: str) -> str:
    """根据扩展名分发提取逻辑，返回纯文本。"""
    ext = os.path.splitext(path)[1].lower()
    if ext in TEXT_EXTS:
        text = _read_text_file(path)
        if ext in (".csv", ".tsv"):
            text = _read_csv_text(path)
        return text
    if ext == ".pdf":
        return _extract_pdf(path)
    if ext == ".docx":
        return _extract_docx(path)
    raise ValueError(
        f"不支持的扩展名 {ext!r}。\n"
        f"支持：{sorted(TEXT_EXTS)} / .pdf / .docx\n"
        f"若为标准文本但扩展名特殊，请先重命名为 .txt 再上传，或用 Read 工具读取。"
    )


def main() -> int:
    ap = argparse.ArgumentParser(
        description="简历 / JD 文件文本提取（txt/md/json/csv/html/pdf/docx）"
    )
    ap.add_argument("--input", "-i", help="输入文件路径（简历或 JD）")
    ap.add_argument("--output", "-o", help="可选：将提取文本写到的输出文件（UTF-8）")
    ap.add_argument("--list-formats", action="store_true", help="列出支持的格式后退出")
    args = ap.parse_args()

    if args.list_formats:
        print("支持的输入格式：")
        print("  纯文本类 : " + ", ".join(sorted(TEXT_EXTS)))
        print("  PDF      : .pdf  (依赖 pypdf，自动安装)")
        print("  Word     : .docx (依赖 python-docx，自动安装)")
        return 0

    if not args.input:
        ap.error("必须提供 --input 文件路径（或用 --list-formats 查看支持格式）")

    if not os.path.isfile(args.input):
        sys.stderr.write(f"[错误] 文件不存在：{args.input}\n")
        return 2

    try:
        text = extract(args.input)
    except Exception as exc:  # noqa: BLE001
        sys.stderr.write("[提取失败] " + "\n".join(str(exc).splitlines()) + "\n")
        return 1

    # stdout 输出纯文本供 Agent 捕获；状态信息走 stderr，避免污染文本。
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
        sys.stderr.write(
            f"[完成] 提取 {len(text)} 字符 -> {args.output}\n"
        )
    # 始终向 stdout 输出文本本体（Agent 直接使用）
    sys.stdout.write(text)
    if not text.endswith("\n"):
        sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001
        traceback.print_exc()
        sys.exit(3)
