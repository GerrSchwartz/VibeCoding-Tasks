#!/bin/bash

df -h | awk '
NR == 1 { next }
{
    fs   = $1
    use  = $5
    pct  = use
    gsub(/%/, "", pct)

    printf "%-30s %6s", fs, use

    if (pct + 0 > 90) {
        printf "   WARNING: заполнение %s%% превышает 90%%!\n", pct
    } else {
        printf "\n"
    }
}'
