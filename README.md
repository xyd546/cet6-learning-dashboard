# CET-6 英语词汇学习驾驶舱 v0.2

纯前端离线词汇学习系统，无需网络、无需后端。

## 使用方式

**双击 `index.html` 即可开始学习**

## 功能模块

| 模块 | 说明 |
|------|------|
| 01 学习驾驶舱 | 全局进度、已会/重点词统计 |
| 02 List总目录 | 快速跳转任一List |
| 03 全局词库搜索 | 2227词全文搜索+筛选 |
| 04 重点回炉中心 | 星标词集中复习+导出 |

## 目录结构

```
CET6_英语词汇学习驾驶舱_离线版_v0.2/
├── index.html              ← 主入口（双击打开）
├── .nojekyll              ← GitHub Pages 必需
├── data/                   ← 词库数据
│   ├── cet6_manifest.json
│   └── cet6_manifest.js
├── lists/                  ← 30个List页面（含返回按钮）
│   └── cet6_wordlist1-30_*.html
├── tools/                  ← 构建脚本
│   └── build_portal.py
├── archive_original_lists/ ← 原始母版归档（不参与日常使用）
│   └── [备份文件]
└── README.md
```

## 核心技术

- 纯前端：HTML/CSS/JavaScript，无框架依赖
- 离线运行：无外部CDN、无网络请求
- 状态持久化：localStorage 保存学习进度
- 语音朗读：Web Speech API
- 响应式设计：支持手机和电脑

## GitHub Pages 发布

将整个目录 push 到 GitHub 仓库，启用 GitHub Pages 即可访问。

`.nojekyll` 文件确保 GitHub Pages 不会用 Jekyll 处理页面。

## 词库统计

- List 数量：30
- 词汇总量：2227
- 版本：v0.2