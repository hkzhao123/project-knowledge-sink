#!/usr/bin/env python3
import os
import sys
from pathlib import Path

# 导入sink_knowledge中的函数
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from sink_knowledge import (
    load_existing_content,
    count_tokens,
    compress_content,
    archive_old_content,
    rebuild_content,
    parse_sections,
    MAX_TOKENS,
    CLAUDE_MD_PATH
)

def main():
    import argparse
    parser = argparse.ArgumentParser(description="手动压缩CLAUDE.md文件")
    parser.add_argument("--max-tokens", type=int, default=MAX_TOKENS, help="最大token数")
    parser.add_argument("--dry-run", action="store_true", help="仅预览，不写入")
    parser.add_argument("--force", action="store_true", help="即使未超过阈值也强制压缩")

    args = parser.parse_args()

    content = load_existing_content()
    current_tokens = count_tokens(content)

    print(f"当前大小: {current_tokens:,} / {args.max_tokens:,} tokens ({current_tokens/args.max_tokens*100:.1f}%)")

    if not args.force and current_tokens <= args.max_tokens:
        print("✅ 当前大小在阈值内，无需压缩")
        return

    print("🔄 开始压缩...")

    # 备份
    archive_old_content(content)

    # 压缩
    compressed_content = compress_content(content, target_ratio=0.7)
    new_tokens = count_tokens(compressed_content)

    print(f"✅ 压缩完成: {new_tokens:,} tokens (减少了 {current_tokens - new_tokens:,} tokens)")

    if args.dry_run:
        print("\n===== 压缩后预览 =====")
        print(compressed_content[:1000] + "..." if len(compressed_content) > 1000 else compressed_content)
        return

    # 写入
    with open(CLAUDE_MD_PATH, "w", encoding="utf-8") as f:
        f.write(compressed_content)

    print(f"✅ 已写入CLAUDE.md")

if __name__ == "__main__":
    main()
