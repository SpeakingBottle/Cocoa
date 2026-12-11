# .agents/hooks —— 仓库卫生钩子

## check_version_annotations.py

检测活文档与代码注释里的**版本演进标注**，例如：

- `vX.Y.Z：xxx`
- `（vX.Y.Z）`
- `vX.Y.Z 审查` / `vX.Y.Z 新增` / `vX.Y.Z 修复`
- `本版新增：xxx` / `反馈编号：F-001`
- `Added in vX.Y.Z` / `Since vX.Y.Z` / `vX.Y.Z fixed ...`

约定见 `AGENTS.md` ②「文档规则①」：活文档只写系统**当前**状态，更新时把段落重写成最终形态，不叠加「本版新增 / 修改」「反馈编号」等演进注释。演进记录只留 `doc/history-version/` 与 `CHANGELOG.md`。

### 为什么需要它

约定写在 `AGENTS.md` 里，但**约定不是检查**——上下文一长模型就会漏；历史片段复制粘贴也可能重新带进来。

| 入口 | 时机 | 生效范围 | 价值 |
|---|---|---|---|
| 本机 PostToolUse 钩子 | 写入瞬间 | 本机 | 反馈最早，模型上下文还热，当场改 |
| 手动自查 | 收尾 / 发布前 | 本机 | 全仓复查 |
| CI 门禁 | 每次 push / PR | 全员 | 兜住同事与其他工具 |

### 检测口径

- **扫描范围**：代码文件只扫注释段；`.md` / `.csv` / `.drawio` 等文档扫整行。
- **代码扩展名**：`.java`、`.xml`、`.vue`、`.ts`、`.js`、`.py`、`.yml`、`.sql`、`.go`、`.rs`、`.sh` 等，完整列表见脚本。
- **文档扩展名**：`.md`、`.csv`、`.drawio`、`.txt`、`.rst`、`.adoc`。
- **只扫注释文本段**：先按引号状态排除字符串字面量，再取行内注释段；跨行块注释与三引号字符串不做完整解析。
- **中英文都覆盖**：中文动词、`本版新增：`、`反馈编号：`，英文 `Added in`、`Since`、`vX.Y.Z fixed` 等。
- **豁免**：
  - `doc/history-version/`：历史归档，本来就该有版本记录；
  - `CHANGELOG.md`：版本演进记录的唯一去处；
  - `.agents/skills/`、`.agents/hooks/`：规范文本与工具自身；
  - 依赖 / 型号版本号（如 `RuoYi v3.9.2`、`model-v2.5`）不会被命中，因为规则要求三段式版本号后接冒号、括号或演进动词。
- **宁可少报，不可错报**：误报会让门禁被绕过，所以豁免是显式的，新增豁免要写进本节。

### 用法

```bash
# 全仓自查：命中即 exit 1
python .agents/hooks/check_version_annotations.py .

# 钩子模式：从 stdin 读工具调用 JSON，只扫本次写入的片段
echo '{"tool_input":{"file_path":"a.py","new_string":"# vX.Y.Z：x"}}' \
  | python .agents/hooks/check_version_annotations.py --hook
```

### 自测

```bash
python .agents/hooks/test_check_version_annotations.py
```

覆盖中英文命中、依赖版本不误报、字符串字面量不误报、豁免路径。

### 本机钩子注册（可选）

在项目根建 `.claude/settings.json`（该目录默认在 `.gitignore` 中）：

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "python \"<仓库绝对路径>/.agents/hooks/check_version_annotations.py\" --hook",
            "timeout": 20,
            "statusMessage": "检查版本演进标注"
          }
        ]
      }
    ]
  }
}
```

写好若未生效：会话开始时 `.claude/` 下还没有 settings 文件，配置监听不会覆盖该目录——打开一次 `/hooks` 或重启 Claude Code 即可。

### CI

`.github/workflows/ci.yml` 的 `repo-gate` job 会执行：

```bash
python .agents/hooks/check_version_annotations.py .
python .agents/hooks/check_doc_tables.py .
python .agents/hooks/test_check_version_annotations.py
```

命中或自测失败即红；修复后重新提交。`template-selftest` job 另外执行
`python .agents/hooks/check_template.py .`。

## check_template.py

模板仓库专用自测，确保从模板创建的新项目不会继承模板残留：

1. **源仓库状态**：`.template-version` 是语义化版本；`AGENTS.md`、`CHANGELOG.md`、
   `testing-strategy.md` 保留约定占位符；README 仍是 Cocoa 模板说明并引用仓库图标；
   LICENSE 版权人是模板作者；两份 CSV 仍是骨架表头；`.gitignore` 没有混入项目专属条目。
2. **初始化契约**：把仓库复制到临时目录，按 `project-init` 的口径做一次参考初始化，
   再断言占位符归零、README 不含 Cocoa、模板图标已删除、LICENSE 不保留模板作者、
   `.template-version` 与 `project-init` 已删除、CHANGELOG 含初始版本与模板溯源，
   并跑一遍 `check_version_annotations.py` 与 `check_doc_tables.py`。

```bash
python .agents/hooks/check_template.py .
```

缺少 `.template-version` 的已初始化项目会自动跳过；README 仍在介绍 Cocoa 却没有
`.template-version` 时判为模板被破坏，exit 1。CI 的 `template-selftest` job 执行本脚本。

## check_doc_tables.py

校验 `doc/system-design/*.csv` 每行列数与表头一致；空行忽略，带引号的逗号由 `csv` 模块处理。

```bash
python .agents/hooks/check_doc_tables.py .
```

列数不一致或表头有空列名时 exit 1，输出 `文件:行号: 列数 N，表头 M`。
