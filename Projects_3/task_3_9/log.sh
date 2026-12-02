#1/bin/bash

FILE_PATH="./system.log"
ERROR_CODE=1

if [ -f "$FILE_PATH" ]; then
	echo "Файл найден"
else
	echo "Файла не существует"
fi


case %ERROR_CODE in
	0)
		echo "Ошибок нет";;
	1)
		echo "Ошибка";;
	*)
		echo "Неизвестный код";;
esac
