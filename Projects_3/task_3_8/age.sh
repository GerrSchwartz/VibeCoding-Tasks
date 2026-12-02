#!/bin/bash

CURRENT_YEAR=2026
read -p "Введите год рождения: " BIRTH_YEAR

AGE=$((CURRENT_YEAR - BIRTH_YEAR))

echo "текущий год: $CURRENT_YEAR"
echo "Ваш возраст: $AGE"
