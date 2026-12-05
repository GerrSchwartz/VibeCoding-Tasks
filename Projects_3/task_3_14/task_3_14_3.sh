#!/bin/bash

FILE="students.txt"

SUM=$(awk '{s += $2} END {print s}' "$FILE")

COUNT=$(awk 'END {print NR}' "$FILE")

AVG=$(awk '{s += $2} END {printf "%.2f", s / NR}' "$FILE")

MAX=$(awk 'BEGIN {max = 0} {if ($2 > max) max = $2} END {print max}' "$FILE")

echo "=== Статистика оценок ==="
echo "Сумма всех оценок:  $SUM"
echo "Средняя оценка:     $AVG"
echo "Максимальная оценка: $MAX"
