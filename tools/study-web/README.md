# 本地学习网页服务

这是 RTC 实时通信知识库的本地学习入口，只读仓库笔记与路线数据，不修改笔记内容。

## 启动

在知识库根目录打开 PowerShell，执行：

```powershell
python tools/study_server.py
```

然后访问 <http://127.0.0.1:8765/>。停止时回到运行服务的终端按 `Ctrl+C`。

服务关闭了端口复用（`allow_reuse_address = False`），若 8765 端口已被旧实例占用会直接报错；请先结束旧的 `study_server.py` 进程再启动。

## 前端工程（React + Tailwind）

- 源码目录：`tools/study-web-src/`（React 19、Tailwind CSS 3、Vite 6、TypeScript、Lucide 图标、marked）。
- 打包产物：`tools/study-web/dist/`，本地离线加载，不依赖外网 CDN，可直接提交到公开仓库。
- 修改前端源码后重新构建：

```powershell
cd tools/study-web-src
npm install --cache ../../.npm-cache   # 工作区内缓存（已加入 .gitignore）
npm run typecheck
npm run build
```

Python 服务直接返回 `dist/index.html` 并托管 `dist/assets`（已移除旧版 v1 静态文件与 `/static/` 回退）。后端代码按职责拆分为 `tools/study_server/` 包，仍保留 `tools/study_server.py` 作为兼容启动入口。新增笔记后可请求 `/api/refresh` 重建内存目录，无需重启服务。

练习代码目录默认读取 `E:\Cache\CppPractice`，可通过环境变量 `RTC_CODE_DIR` 覆盖；监听地址与端口默认 `127.0.0.1:8765`，可通过 `RTC_STUDY_HOST` / `RTC_STUDY_PORT` 覆盖。

## 功能

- **进度看板（默认首页）**：自动读取真实学习进度并可视化——算法通过题数与代码查看、零基础课进度、RTC 阶段状态、面试经典 150 题热力格、两周计划对照和下一题入口。
- **学习首页 / 零基础路线 / 专题与语言**：按路线阅读、本机勾选完成状态；专题页包含平行维护的 **C++ 语法专题** 和 **Go 语法专题**（各 8 课完整可运行讲义，串联 Q01–Q04 面试八股、配套实验与岗位路线）以及原有 16 个 RTC 主专题。语言专题数据登记在 `00-知识地图/学习路线/阅读路线.json` 的 `language_topics` 字段，不混入 RTC 概念主链 `concept_order`。
- **概念查找 / 工程实验 / 基础复习**：按目录筛选、全文搜索（按 `/` 聚焦搜索框）、五模块复习入口。
- **算法训练**：150 题与 Hot 100 题单进度筛选、训练路线方法、逐题题解库检索。
- **笔记阅读页**：右侧目录高亮、折叠提示框、代码块一键复制、Obsidian 双链跳转、图片加载、明暗主题切换（`localStorage`）。

## 本地接口

| 接口 | 说明 |
| --- | --- |
| `/api/catalog` | 公开笔记目录、路线与专题结构（不含私有进度文件） |
| `/api/progress` | 实时解析 `00-知识地图/学习路线/我的 RTC 学习进度.md` 与练习代码目录生成 |
| `/api/code?id=27` | 读取 `E:\Cache\CppPractice\<id>.cpp`（仅数字题号） |
| `/api/document?path=...` | 返回公开笔记正文与元数据；若对应算法题已生成动画则附带 `demo_id`，若匹配交互动图则附带 `media_demo_id` |
| `/api/interactive` | 返回 9 大领域的交互动图清单（22 张）、排障案、互动课与速查卡 |
| `/asset?path=...` | 仅返回知识库根目录内的图片文件 |
| `/lessons/demos/<name>.html` | 托管音视频/RTC 交互动图（零依赖单文件 HTML，共 22 张） |
| `/lessons/algo-demos/<name>.html` | 托管已生成的算法题动画演示（离线单文件 HTML，共 287 张） |

## 算法题动画演示

- 播放器模板：`tools/algo_demos/player_template.html`（支持多写法对比、预设示例、自定义输入、指针/区间标注、代码行高亮、自动播放与单步、速度调节、明暗主题同步与高度自适应）。
- 题目源配置：`tools/algo_demos/specs/<题号>.py`（每题一份 `generator_js` 步骤生成逻辑和 `parse_js` 自定义输入解析器，代码面板直接读取 `submit/<题号>.hpp` 行号）。
- 生成产物：`lessons/algo-demos/<id>.html`，单文件离线可打开，也可通过 `algo-demo` 代码块嵌入笔记。

```powershell
python -X utf8 tools/algo_demos/build.py --all          # 构建全部动画
python -X utf8 tools/algo_demos/build.py tools/algo_demos/specs/26.py   # 只构建某题
```

笔记文件名以题号开头（如 `0026 ...md`）且已有对应 `lessons/algo-demos/<id>.html` 时，动画会自动插入到该笔记 `## 独立思考`（或 `## 解法`）开头；`ENG*`、`OF*`、`LCR*` 等非纯数字题号通过 Markdown 中的 `algo-demo` 代码块显式嵌入。修改播放器模板后需用 `--all` 重建全部 HTML。运行 `python -m unittest tools/test_study_server.py -v` 可验证服务端路由、动图绑定与隐私隔离。

## 隐私规则

- `00-知识地图/学习路线/我的 RTC 学习进度.md` 保持 Git 忽略，已从公开文档列表和正文接口中排除，只在本机 `/api/progress` 中解析使用。
- 阅读勾选与主题保存在浏览器 `localStorage`，不会写入知识库。
- 公开克隆中没有私有进度文件或练习目录时，进度接口返回空状态、题单正常显示，页面不会报错。

## 可访问范围

服务只监听 `127.0.0.1`，默认不暴露到局域网。网页是辅助入口，Obsidian 仍然是笔记的主要编辑和双向链接环境。
