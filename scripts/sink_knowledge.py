#!/usr/bin/env python3
import os
import re
import json
import time
import argparse
from datetime import datetime
from pathlib import Path

CLAUDE_MD_PATH = Path.home() / ".claude" / "CLAUDE.md"
ARCHIVE_DIR = Path.home() / ".claude" / "archive"
MAX_TOKENS = 20000  # 上下文窗口10%，默认20万上下文的10%

def count_tokens(text):
    """粗略估算token数，按1token≈4字符计算"""
    return len(text) // 4

def load_existing_content():
    """加载现有CLAUDE.md内容"""
    if not CLAUDE_MD_PATH.exists():
        return ""
    with open(CLAUDE_MD_PATH, "r", encoding="utf-8") as f:
        return f.read()

def parse_sections(content):
    """解析CLAUDE.md的章节结构"""
    sections = {}
    current_section = None
    current_content = []

    for line in content.split("\n"):
        if line.startswith("## "):
            if current_section:
                sections[current_section] = "\n".join(current_content).strip()
            current_section = line[3:].strip()
            current_content = []
        elif current_section is not None:
            current_content.append(line)

    if current_section:
        sections[current_section] = "\n".join(current_content).strip()

    return sections

def extract_existing_entries(section_content):
    """提取章节中的现有条目，去重用"""
    entries = set()
    pattern = r"- \[.*?\]\[.*?\] (.*)"
    for line in section_content.split("\n"):
        match = re.match(pattern, line)
        if match:
            entries.add(match.group(1).strip())
        elif line.strip().startswith("- "):
            entries.add(line.strip()[2:].strip())
    return entries

def add_entry_to_section(sections, category, entry_content, importance=3):
    """添加条目到对应章节"""
    date_str = datetime.now().strftime("%Y-%m-%d")
    importance_stars = "★" * importance + "☆" * (5 - importance)

    # 确保章节存在
    if category not in sections:
        sections[category] = ""

    # 检查是否已存在相同内容
    existing_entries = extract_existing_entries(sections[category])
    if entry_content in existing_entries:
        return False  # 内容已存在，不重复添加

    # 构建新条目
    new_entry = f"- [{date_str}][{importance_stars}] {entry_content}"

    # 添加到章节开头
    if sections[category].strip():
        sections[category] = new_entry + "\n" + sections[category]
    else:
        sections[category] = new_entry

    return True

def rebuild_content(sections):
    """根据章节重建CLAUDE.md内容"""
    header = f"""# 全局用户偏好配置
> 最后更新: {datetime.now().strftime("%Y-%m-%d %H:%M")}
> 大小状态: 计算中...
"""
    content = [header]

    # 按固定顺序排列章节
    section_order = [
        "代码风格规范",
        "架构设计理念",
        "开发工作流",
        "项目特殊约定",
        "历史纠正记录",
        "其他偏好"
    ]

    for section_name in section_order:
        if section_name in sections:
            content.append(f"\n## {section_name}")
            content.append(sections[section_name])

    # 添加不在顺序中的其他章节
    for section_name in sections:
        if section_name not in section_order:
            content.append(f"\n## {section_name}")
            content.append(sections[section_name])

    full_content = "\n".join(content).strip() + "\n"

    # 更新大小状态
    token_count = count_tokens(full_content)
    status_line = f"> 大小状态: {token_count:,} / {MAX_TOKENS:,} tokens ({token_count/MAX_TOKENS*100:.1f}%)"
    full_content = re.sub(r"> 大小状态:.*", status_line, full_content)

    return full_content

def compress_content(content, target_ratio=0.7):
    """压缩内容到目标比例"""
    sections = parse_sections(content)
    target_tokens = int(MAX_TOKENS * target_ratio)

    # 对每个章节的条目按重要程度和时间排序
    for section_name, section_content in sections.items():
        entries = []
        for line in section_content.split("\n"):
            if line.strip().startswith("- "):
                # 解析条目
                match = re.match(r"- \[(.*?)\]\[(.*?)\] (.*)", line)
                if match:
                    date_str, stars, content_text = match.groups()
                    importance = stars.count("★")
                    try:
                        date = datetime.strptime(date_str, "%Y-%m-%d")
                    except:
                        date = datetime.min
                    entries.append((-importance, -date.timestamp(), line))  # 负号用于降序排列

        # 排序：重要程度 > 时间
        entries.sort()
        # 保留前80%的条目
        keep_count = max(1, int(len(entries) * 0.8))
        kept_entries = [e[2] for e in entries[:keep_count]]
        sections[section_name] = "\n".join(kept_entries)

    # 重建内容
    compressed_content = rebuild_content(sections)

    # 如果还是太大，进一步压缩历史纠正记录
    if count_tokens(compressed_content) > target_tokens:
        if "历史纠正记录" in sections:
            lines = sections["历史纠正记录"].split("\n")
            sections["历史纠正记录"] = "\n".join(lines[:10])  # 只保留最近10条
            compressed_content = rebuild_content(sections)

    return compressed_content

def archive_old_content(content):
    """归档旧内容"""
    if not ARCHIVE_DIR.exists():
        ARCHIVE_DIR.mkdir(parents=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_path = ARCHIVE_DIR / f"CLAUDE.md.{timestamp}"

    with open(archive_path, "w", encoding="utf-8") as f:
        f.write(content)

    # 只保留最近10个归档文件
    archives = sorted(ARCHIVE_DIR.glob("CLAUDE.md.*"), reverse=True)
    for old_archive in archives[10:]:
        old_archive.unlink()

def check_and_compress(content):
    """检查大小并在需要时压缩"""
    current_tokens = count_tokens(content)

    if current_tokens > MAX_TOKENS:
        # 先备份当前内容
        archive_old_content(content)
        # 压缩
        compressed_content = compress_content(content)
        return compressed_content

    return content

def main():
    parser = argparse.ArgumentParser(description="沉淀知识到CLAUDE.md")
    parser.add_argument("--content", required=True, help="要沉淀的内容")
    parser.add_argument("--category", required=True, help="分类: code_style/architecture/preferences/conventions/workflow/corrections/other")
    parser.add_argument("--importance", type=int, default=3, choices=[1,2,3,4,5], help="重要程度1-5")
    parser.add_argument("--dry-run", action="store_true", help="仅测试，不写入文件")

    args = parser.parse_args()

    # 分类映射
    category_map = {
        "code_style": "代码风格规范",
        "architecture": "架构设计理念",
        "preferences": "其他偏好",
        "conventions": "项目特殊约定",
        "workflow": "开发工作流",
        "corrections": "历史纠正记录",
        "other": "其他偏好"
    }

    section_name = category_map.get(args.category, "其他偏好")

    # 加载现有内容
    existing_content = load_existing_content()
    sections = parse_sections(existing_content)

    # 添加新条目
    added = add_entry_to_section(sections, section_name, args.content, args.importance)

    if not added:
        print("内容已存在，无需重复添加")
        return

    # 重建内容
    new_content = rebuild_content(sections)

    # 检查大小并压缩
    final_content = check_and_compress(new_content)

    if args.dry_run:
        print("===== 预览内容 =====")
        print(final_content)
        print(f"\nToken 数: {count_tokens(final_content):,} / {MAX_TOKENS:,}")
        return

    # 写入文件
    with open(CLAUDE_MD_PATH, "w", encoding="utf-8") as f:
        f.write(final_content)

    token_count = count_tokens(final_content)
    print(f"✅ 已成功沉淀知识到CLAUDE.md")
    print(f"📊 当前大小: {token_count:,} / {MAX_TOKENS:,} tokens ({token_count/MAX_TOKENS*100:.1f}%)")

if __name__ == "__main__":
    main()
