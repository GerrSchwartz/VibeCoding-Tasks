#!/bin/bash

echo "=== Файл до замены ==="
sed 's/ /[space]/g' sequences.txt

sed -i 's/ /\t/g' sequences.txt

echo -e "\n=== Файл после замены ==="
sed 's/\t/[TAB]/g' sequences.txt
