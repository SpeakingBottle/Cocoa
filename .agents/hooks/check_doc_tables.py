#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验设计文档 CSV 的列一致性。

约定：`doc/system-design/*.csv` 每行的列数必须与表头一致。
空行忽略；带引号的逗号由 csv 模块处理。

用法：
    python .agents/hooks/check_doc_tables.py .

退出码：0 = 通过；1 = 列数不一致；2 = 用法错误。
"""

from __future__ import annotations

import csv
import os
import sys


def iter_csv_files(root: str):
    design_dir = os.path.join(root, "doc", "system-design")
    if not os.path.isdir(design_dir):
        return
    for name in sorted(os.listdir(design_dir)):
        if name.lower().endswith(".csv"):
            yield os.path.join(design_dir, name)


def check_file(path: str, rel_path: str):
    errors = []
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if not header:
            return [f"{rel_path}: 表头为空"]
        if any(not cell.strip() for cell in header):
            errors.append(f"{rel_path}:1: 表头存在空列名")
        width = len(header)
        for row in reader:
            if not row or all(not cell.strip() for cell in row):
                continue
            if len(row) != width:
                errors.append(
                    f"{rel_path}:{reader.line_num}: 列数 {len(row)}，表头 {width}"
                )
    return errors


def main(argv) -> int:
    root = "."
    for arg in argv[1:]:
        if not arg.startswith("-"):
            root = arg
            break
    root = os.path.abspath(root)
    if not os.path.isdir(root):
        print(f"目录不存在：{root}", file=sys.stderr)
        return 2

    errors = []
    for path in iter_csv_files(root):
        rel = os.path.relpath(path, root).replace("\\", "/")
        errors.extend(check_file(path, rel))

    for error in errors:
        print(error)
    if errors:
        print(f"\n发现 {len(errors)} 处 CSV 列数不一致。", file=sys.stderr)
        return 1
    print("CSV 列一致性检查通过。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
