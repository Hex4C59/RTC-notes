# 本地学习网页服务

这是 RTC 实时通信知识库的本地学习入口。它读取 `00-知识地图/学习路线/阅读路线.json` 和公开 Markdown 文件，不修改笔记内容。

## 启动

在知识库根目录打开 PowerShell，执行：

```powershell
python tools/study_server.py
```

然后访问 <http://127.0.0.1:8765/>。停止时回到运行服务的终端按 `Ctrl+C`。

如果新增了笔记或调整了路线，重启服务即可重新扫描。

## 功能

- 零基础路线按顺序阅读和本机完成标记
- 16 个专题的讲义、概念和工程实验入口
- 全文搜索，以及按目录筛选概念
- C++17 力扣与大厂手撕算法入口
- 笔记的上一篇、下一篇和相对路径复制
- 主题和进度保存在浏览器 `localStorage`，不会写入知识库

界面采用 [Flowbite Admin Dashboard](https://github.com/themesberg/flowbite-admin-dashboard) 的开源设计体系，所需 CSS 已保存为 `flowbite.min.css`，因此本地服务不依赖 CDN。Flowbite Admin Dashboard 使用 Tailwind CSS 和 Flowbite，源码采用 MIT 许可证。

服务只监听 `127.0.0.1`，默认不会暴露到局域网。网页是辅助入口，Obsidian 仍然是笔记的主要编辑和双向链接环境。
