#!/bin/bash

for i in {1..10}; do
    echo "Это файл test${i}.txt" > "test${i}.txt"
    echo "Создан test${i}.txt"
done

i=10
while [ $i -ge 1 ]; do
    rm "test${i}.txt"
    echo "Удалён test${i}.txt"
    ((i--))
done
