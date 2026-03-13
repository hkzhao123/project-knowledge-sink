# Project Knowledge Sink Skill for Claude Code

一个强大的 Claude Code 技能，自动沉淀你的开发知识和偏好，让 Claude 越来越懂你的开发直觉。

## ✨ 功能特性

- 🧠 **自动知识沉淀**：自动分析对话中的代码建议、风格偏好、架构设计理解
- 📝 **结构化存储**：将知识分类保存到系统级 CLAUDE.md，永久生效
- 📏 **边界约束**：严格控制文件大小不超过上下文窗口的 10%，自动压缩优化
- 🎯 **智能优先级**：按重要程度保留内容（架构设计 > 代码规范 > 团队约定 > 个人偏好）
- 🔒 **本地隐私**：所有数据保存在本地，不会上传到任何服务器
- ♻️ **自动归档**：过时内容自动备份，支持历史回溯

## 🚀 安装

```bash
skills add your-username/project-knowledge-sink -g
```

或者直接从 GitHub 安装：
```bash
skills add https://github.com/your-username/project-knowledge-sink -g
```

## 🎯 使用方法

安装后不需要手动操作，技能会自动触发：

1. 当你提到代码风格、命名规范、注释要求时自动沉淀
2. 当你讨论架构设计、技术选型、系统设计理念时自动保存
3. 当你表达对工具、框架、库的偏好时自动记录
4. 当你纠正 Claude 的错误理解时自动存档

所有内容都会自动保存到 `~/.claude/CLAUDE.md`，Claude 每次启动都会自动加载这些偏好。

## 🔧 手动命令

```bash
# 查看当前知识库状态
python3 ~/.claude/skills/project-knowledge-sink/scripts/status.py

# 手动触发压缩优化
python3 ~/.claude/skills/project-knowledge-sink/scripts/compress_claude_md.py

# 手动添加知识
python3 ~/.claude/skills/project-knowledge-sink/scripts/sink_knowledge.py \
  --content "Go代码使用驼峰命名" \
  --category code_style \
  --importance 4
```

## 📁 知识库结构

自动维护清晰的章节结构：

```markdown
# 全局用户偏好配置
> 最后更新: 2026-01-01
> 大小状态: 12,345 / 20,000 tokens (61.7%)

## 代码风格规范
## 架构设计理念
## 开发工作流
## 项目特殊约定
## 历史纠正记录
## 其他偏好
```

## ⚙️ 配置

默认配置已经很智能，你也可以自定义：
- 修改 `scripts/sink_knowledge.py` 中的 `MAX_TOKENS` 调整大小阈值
- 自定义分类和优先级规则
- 调整压缩策略和保留规则

## 📝 示例

### 输入
```
我写Go代码的时候喜欢用驼峰命名，函数名首字母大写表示公开，小写表示私有
```

### 自动沉淀
```markdown
## 代码风格规范
- [2026-01-01][★★★★] Go语言命名规范：使用驼峰命名法，函数名首字母大写表示公开，小写表示私有
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License
