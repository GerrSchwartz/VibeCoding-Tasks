#!/bin/bash

if [ $# -eq 2 ]; then
	echo "Экспрессия гена $1: $2"
else
	echo "Некорректное число аргументов"
fi
