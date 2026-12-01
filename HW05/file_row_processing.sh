#!/usr/bin/env bash
# 从 rows.txt 读取行号，从 mobydick.txt 提取对应行并显示，同时统计处理行数，
# 结果写入 post_processing_file.txt
set -euo pipefail

input_text=mobydick.txt
rows_file=rows.txt
output_file=post_processing_file.txt

# 结果文件先清空，避免上次运行的残留内容混进来
: > "$output_file"

processed=0
while IFS= read -r line_no || [ -n "$line_no" ]; do
    if [ -z "$line_no" ]; then
        continue
    fi
    case "$line_no" in
        *[!0-9]*)
            echo "错误：'$line_no' 不是合法的行号" >&2
            exit 1
            ;;
    esac
    content=$(sed -n "${line_no}p" "$input_text")
    printf '第 %s 行: %s\n' "$line_no" "$content" | tee -a "$output_file"
    processed=$((processed + 1))
done < "$rows_file"

printf '共处理 %d 行\n' "$processed" | tee -a "$output_file"
