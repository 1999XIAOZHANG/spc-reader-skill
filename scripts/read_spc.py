"""
read_spc.py

SPC 光谱文件解析工具（仅解析读取部分）。

基于 pyspectra 的 read_spc_dir，把一个文件夹下的所有 .spc 文件读成
pandas.DataFrame（行=光谱样本，列=波数）以及元信息字典。

用法：
    # 读取单个文件夹
    python read_spc.py --dir "path/to/spc_folder"

    # 读取并导出 CSV
    python read_spc.py --dir "path/to/spc_folder" --out "spectra.csv"

    # 在根目录下递归查找含 .spc 的文件夹并逐个读取
    python read_spc.py --root "path/to/data" --keyword sample
"""
import os
import argparse
from contextlib import redirect_stdout
from typing import Tuple, Dict, List

import pandas as pd
from pyspectra.readers.read_spc import read_spc_dir


def load_spc_data(folder: str) -> Tuple[pd.DataFrame, Dict]:
    """
    读取指定文件夹中的所有 SPC 文件。

    参数：
        folder: 包含 .spc 文件的文件夹路径。

    返回：
        df_spc: 光谱数据 DataFrame（行=样本，列=波数）。
        dict_spc: pyspectra 返回的 SPC 元信息字典。
    """
    # pyspectra 读取时会向 stdout 打印大量日志，这里静默处理。
    with open(os.devnull, "w") as devnull:
        with redirect_stdout(devnull):
            df_spc, dict_spc = read_spc_dir(folder)
    return df_spc, dict_spc


def find_folders_with_spc(rootpath: str, keyword: str = None) -> List[str]:
    """
    在根目录下递归查找包含 .spc 文件的文件夹。

    参数：
        rootpath: 搜索根目录。
        keyword: 文件夹名需包含的关键词；None 表示不过滤。

    返回：
        匹配到的文件夹路径列表。
    """
    matching_folders = []
    for dirpath, dirnames, filenames in os.walk(rootpath):
        base = os.path.basename(dirpath)
        if keyword is not None and keyword not in base:
            continue
        has_spc = any(fname.lower().endswith(".spc") for fname in filenames)
        if has_spc:
            matching_folders.append(dirpath)
    return matching_folders


def main():
    parser = argparse.ArgumentParser(description="解析读取 SPC 光谱文件")
    parser.add_argument("--dir", help="直接读取的单个 SPC 文件夹路径")
    parser.add_argument("--root", help="递归查找含 .spc 文件夹的根目录")
    parser.add_argument("--keyword", default=None, help="配合 --root：文件夹名关键词过滤")
    parser.add_argument("--out", default=None, help="导出 CSV 路径（仅 --dir 模式）")
    args = parser.parse_args()

    if not args.dir and not args.root:
        parser.error("必须提供 --dir 或 --root 之一")

    if args.dir:
        folders = [args.dir]
    else:
        folders = find_folders_with_spc(args.root, args.keyword)
        if not folders:
            print(f"[WARN] 未在 '{args.root}' 下找到含 .spc 的文件夹")
            return
        print(f"[INFO] 找到 {len(folders)} 个含 .spc 的文件夹")

    for folder in folders:
        name = os.path.basename(folder.rstrip("/\\"))
        df_spc, dict_spc = load_spc_data(folder)
        print(f"\n[INFO] 文件夹: {name}")
        print(f"[INFO] 读取完成：{len(df_spc)} 条光谱样本，{len(df_spc.columns)} 个波数")
        print(f"[INFO] 波数范围: {df_spc.columns.min()} ~ {df_spc.columns.max()}")

        if args.out and args.dir:
            df_spc.to_csv(args.out)
            print(f"[INFO] 已导出到: {args.out}")


if __name__ == "__main__":
    main()
