#!/usr/bin/env python3
import os
from pathlib import Path
from sink_knowledge import load_existing_content, count_tokens, MAX_TOKENS, CLAUDE_MD_PATH, ARCHIVE_DIR

def main():
    content = load_existing_content()
    current_tokens = count_tokens(content)

    print("📊 CLAUDE.md 状态")
    print("=" * 40)
    print(f"文件路径: {CLAUDE_MD_PATH}")
    print(f"当前大小: {current_tokens:,} tokens")
    print(f"最大限制: {MAX_TOKENS:,} tokens")
    print(f"使用比例: {current_tokens/MAX_TOKENS*100:.1f}%")
    print(f"状态: {'✅ 正常' if current_tokens <= MAX_TOKENS else '⚠️ 超过阈值，需要压缩'}")
    print()

    # 统计各章节大小
    from sink_knowledge import parse_sections
    sections = parse_sections(content)
    print("📑 各章节大小统计:")
    for section_name, section_content in sections.items():
        section_tokens = count_tokens(section_content)
        percentage = section_tokens / current_tokens * 100 if current_tokens > 0 else 0
        print(f"  • {section_name}: {section_tokens:,} tokens ({percentage:.1f}%)")

    # 归档文件统计
    if ARCHIVE_DIR.exists():
        archives = list(ARCHIVE_DIR.glob("CLAUDE.md.*"))
        print()
        print(f"📦 归档文件: {len(archives)} 个")
        if archives:
            latest_archive = sorted(archives, reverse=True)[0]
            size = latest_archive.stat().st_size // 1024
            print(f"  最新归档: {latest_archive.name} ({size} KB)")

if __name__ == "__main__":
    main()
