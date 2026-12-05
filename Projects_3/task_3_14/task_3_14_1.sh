#!/bin/bash

FILE="students.txt"

echo "=== Имена студентов ==="
awk '{print $1}' "$FILE"

echo
echo "=== Оценки ==="
awk '{print $2}' "$FILE"

echo
echo "=== Номера строк и имена ==="
awk '{print NR ": " $1}' "$FILE"
