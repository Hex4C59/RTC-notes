# 阅读路线与结构维护

`00-知识地图/学习路线/阅读路线.json` 是课程顺序、概念主链、专题配套列表与实验目录的唯一维护数据。它不记录个人掌握状态，也不记录运行通过结果。

在知识库根目录用 Python 3.9 及以上版本执行，无须第三方包：

```bash
python3 tools/vault_structure.py --check
```

修改路线数据后生成导航与目录，再检查：

```bash
python3 tools/vault_structure.py --sync --check
```

工具维护概念笔记、入门课程与专题讲义的阅读导航、专题说明的配套概念导航、概念链、专题入口、实验目录、验证索引和课程路线 Canvas。机制正文、实验步骤、历史验证结果与原有其他 Canvas 不由工具生成。

检查覆盖数据与生成视图是否一致、全部核心概念是否入链、公开 Markdown 的双向链接及章节锚点、页面相对路径和 Canvas 引用。原始参考资料使用其原有独立校验工具；公开克隆缺少本地参考区时，指向该区的已知来源入口计为可选缺失，不影响核心链接检查。历史日志与个人记录不按课程页面重写。

新增概念时先完成正文与参考来源，再登记 `topics[].concepts`、`concept_order` 与 `concept_owner`。新增课程或实验也先创建材料，再登记对应路线。`--report` 可指定一个不存在的 JSON 路径保存检查结果，程序拒绝覆盖已有报告。

本次文件迁移对照见 `scripts/path_migrations.json`；它只记录旧位置与新位置，不参与阅读顺序生成。

一次性历史维护脚本（`fix_offer_descriptions.py`、`remove_generic_concept_openings.py`、`sync_leetcode_descriptions.py`）已归档到 `tools/scripts/`，顶层保留日常入口（`vault_structure.py`、`vault_interview.py`、`vault_cases.py`、`readability_audit.py`、`study_server.py`、`test_study_server.py`、`test_lessons.cjs`）。

## 学习台服务端单元测试

```bash
python3 -m unittest tools/test_study_server.py -v
```

覆盖 `manifest.json` 完整性、私有文件隔离、防路径穿越、`/api/catalog`、`/api/interactive`、`/api/document` 的 `media_demo_id` 绑定以及排障动图静态托管，无需第三方依赖；推送 `main` 分支时会由 `.github/workflows/check.yml` 与结构/题库/可读性及算法动画校验一并执行。

## 离线演示复测（维护者选做）

阅读网页只需浏览器。要在修改后批量复测，另备 Node.js、playwright-core 与已安装的 Chrome 或 Chromium。本次用 Node.js 24.22.1、playwright-core 1.66.1 和 Chrome 159。以下命令从知识库根目录执行。首次取得依赖需联网。已经有对应模块时把 NODE_PATH 指向它所在的 node_modules，跳过安装。

Windows PowerShell 示例使用 Chrome 常见安装位置。若 Test-Path 输出 False，先把 BROWSER_BIN 改为已安装浏览器程序的实际路径。同一终端重复运行时换一个全新的报告目录。

```powershell
$work = Join-Path $env:TEMP ("course-browser-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $work | Out-Null
npm.cmd install --prefix "$work" --cache "$work/cache" --ignore-scripts --no-fund --no-audit playwright-core@1.66.1
$env:NODE_PATH = "$work/node_modules"
$env:BROWSER_BIN = "$env:ProgramFiles/Google/Chrome/Application/chrome.exe"
Test-Path $env:BROWSER_BIN
node tools/test_lessons.cjs "$work/report"
```

Linux 上需要在本系统安装能以普通用户运行的浏览器。以下示例向当前系统查询 chromium 或 google-chrome 的路径，查询失败就停止，不改浏览器的安全设置。WSL 里没有浏览器时可以直接在 Windows 复测。

```bash
(
set -e
work=$(mktemp -d)
npm install --prefix "$work" --cache "$work/cache" --ignore-scripts --no-fund --no-audit playwright-core@1.66.1
export NODE_PATH="$work/node_modules"
BROWSER_BIN=$(command -v chromium || command -v google-chrome)
export BROWSER_BIN
node tools/test_lessons.cjs "$work/report"
printf '%s\n' "$work/report"
)
```

脚本在独立的离线浏览器环境中打开本地演示。它会展开答案，操作第一天的按钮、速查卡、入门题和排障选择，检查播放器模型并按四种宽度比较页面宽度。只有命令正常结束且新目录中生成 passed.json 才表示本组断言成立。first-lessons.json 保存选项和结果，player-browser.json 是三组程序模拟记录。摄像头、麦克风和真实通话都不在这个检查范围。

## 面试题库检查

题库正文在 10-课程/岗位与面试/面试八股文/，题号、追问、独立题、公开措辞和四条路线可用下面的标准库检查：

命令：python3 tools/vault_interview.py --json E:/Cache/TestResults/RtcInterview/interview-check.json

该命令只读题页和路线，不生成答案。岗位材料与项目源码对应只放在被 Git 忽略的 learning-records/题库维护/。

## 零基础可读性检查

主线课程改动后可运行以下检查，确认易读版、前 14 节和16 个专题保留场景、练习答案和完成标准，并拒绝字面换行残留。

```bash
python3 tools/readability_audit.py
```



