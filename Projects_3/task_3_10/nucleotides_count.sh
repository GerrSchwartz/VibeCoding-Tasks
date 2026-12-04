#!/bin/bash

printf "%-25s %8s %8s %8s %8s\n" "Файл" "A" "T" "G" "C"
printf "%-25s %8s %8s %8s %8s\n" "-------------------------" "--------" "--------" "--------" "--------"

for file in *.fasta; do
    [ -f "$file" ] || continue

    [ -s "$file" ] || continue

    awk -v fname="$(basename "$file")" '
        /^>/ { next }
        {
            seq = toupper($0)
            n = length(seq)
            for (i = 1; i <= n; i++) {
                ch = substr(seq, i, 1)
                if      (ch == "A") a++
                else if (ch == "T") t++
                else if (ch == "G") g++
                else if (ch == "C") c++
            }
        }
        END {
            printf "%-25s %8d %8d %8d %8d\n", fname, a+0, t+0, g+0, c+0
        }
    ' "$file"
done
