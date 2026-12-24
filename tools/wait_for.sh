#!/bin/bash
# Wait for a process or a mark in a log, look every 15 s, return AT ONCE when it is there (never a fixed "sleep 590").
#   tools/wait_for.sh pid PID… [-- SECONDS]            until none of the processes runs
#   tools/wait_for.sh log FILE REGEX [-- SECONDS]      until a line of FILE matches REGEX
# SECONDS (default 570) is the longest wait, not the wait. Exit 0 = it is there, 1 = still running (ask again).
max=570; a=(); while [ $# -gt 0 ]; do [ "$1" = -- ] && { max=$2; break; }; a+=("$1"); shift; done
end=$((SECONDS + max)); kind=${a[0]}
while :; do
  case $kind in
    pid) on=0; for p in "${a[@]:1}"; do kill -0 "$p" 2> /dev/null && on=1; done; [ $on = 0 ] && { echo "ended"; exit 0; };;
    log) grep -qE "${a[2]}" "${a[1]}" 2> /dev/null && { grep -E "${a[2]}" "${a[1]}" | tail -1 | cut -c1-300; exit 0; };;
    *) sed -n 2,5p "$0"; exit 2;;
  esac
  left=$((end - SECONDS)); [ $left -le 0 ] && { echo "still running after $max s"; exit 1; }; sleep $((left < 15 ? left : 15))
done
