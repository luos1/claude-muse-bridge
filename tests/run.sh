#!/usr/bin/env bash
# 시험 묶음을 동시에 돌린다.
cd "$(dirname "$0")" && p=(); for c in Talk Safety Daily Hook; do python3 -W ignore -m unittest "test_bridge.$c" & p+=($!); done
rc=0; for x in "${p[@]}"; do wait "$x" || rc=1; done; exit $rc
