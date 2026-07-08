# spc-reader-skill

一个用于**解析读取 SPC 光谱文件（`.spc`）** 的 AI Agent Skill，基于 [`pyspectra`](https://pypi.org/project/pyspectra/) 封装，把光谱数据读取为 `pandas.DataFrame`（行=样本，列=波数）并提取元信息。

只负责**解析读取**，不含峰高/峰面积计算、归一化、统计分析、绘图等下游处理。

## 功能

- 读取单个文件夹下的所有 `.spc` 文件，合并为一个 `DataFrame`
- 在根目录下递归查找含 `.spc` 的文件夹并批量读取
- 提取每个 SPC 文件的元信息
- 将解析结果导出为 CSV

## 目录结构

```
spc-reader-skill/
├── SKILL.md              # Skill 入口（说明 + 触发条件）
├── README.md             # 本文件
└── scripts/
    └── read_spc.py       # 可直接运行的解析脚本
```

## 依赖

```bash
pip install pyspectra pandas
```

## 用法

### 命令行

读取一个文件夹下的所有 SPC：

```bash
python scripts/read_spc.py --dir "path/to/spc_folder"
```

读取并导出为 CSV：

```bash
python scripts/read_spc.py --dir "path/to/spc_folder" --out "spectra.csv"
```

在根目录下递归查找含 `.spc` 的文件夹并逐个读取：

```bash
python scripts/read_spc.py --root "path/to/data" --keyword sample
```

### 在代码中调用

```python
from read_spc import load_spc_data, find_folders_with_spc

# 读取单个文件夹
df_spc, dict_spc = load_spc_data("path/to/spc_folder")
print(df_spc.shape)          # (样本数, 波数点数)
print(df_spc.columns[:5])    # 前 5 个波数

# 批量查找并读取
folders = find_folders_with_spc("path/to/data", keyword="sample")
for folder in folders:
    df_spc, dict_spc = load_spc_data(folder)
```

## 数据模型

`read_spc_dir(folder)` 返回两个对象：

| 对象 | 类型 | 说明 |
|------|------|------|
| `df_spc` | `DataFrame` | 每一行是一条光谱样本，每一列是一个波数（wavenumber），值为强度 |
| `dict_spc` | `dict` | 每个 SPC 文件对应的元信息（文件名 → 元数据） |

## 作为 Agent Skill 使用

将 `spc-reader-skill/` 目录放入对应工具的 skills 目录即可：

- **Trae**：`.trae/skills/spc-reader-skill/`
- **Claude Code**：`.claude/skills/spc-reader-skill/`

Skill 的 `SKILL.md` 中 `description` 已声明触发条件，当用户请求读取/解析 SPC 文件时会被调用。

## License

MIT
