#!/bin/bash

data_dir="${sler_DATA_DIR:-sler_data}"
rules_dir='rules'
in="rules/tarin/5nRules.txt" # 输入的规则文件路径
out="rules/tarin/5nRules-re.txt" # 输出的等价规则文件路径

# read arguments
while [[ $# -gt 0 ]]; do
  case "$1" in
  "-f" | "-file" | "-i" | "-in" | "-input" | "-R" | "rules")
    in="${2}"
    shift 2
    ;;
  "-o" | "-out" | "-output")
    out="${2}"
    shift 2
    ;;
  "-spes")
    out="${rules_dir}/rules.spes.txt"
    shift
    ;;
  *)
    positional_args+=("${1}")
    shift
    ;;
  esac
done

echo "Begin rule ${in} verifying. Output EQ rules to ${out}"
gradle :superopt:run --args="VerifyRules -R=${in} -o=${out}"
# echo "$(wc -l "${out}" | cut -f1 -d' ') non-reducible rules discovered."
