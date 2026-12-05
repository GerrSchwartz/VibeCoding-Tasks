#!/bin/bash

check_root() {
	if [[ $EUID -ne 0 ]]; then
        	echo "Ошибка: скрипт запущен не от имени суперпользователя" >&2
        	exit 1
	else
		echo "Скрипт запущен от имени суперпользователя"
	fi
}

check_root
