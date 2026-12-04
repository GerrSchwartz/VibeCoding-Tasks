#!/bin/bash

COUNT=0

while [ $COUNT -le 20 ]; do
	if [ $COUNT -eq 15 ]; then
		break
	fi

	if [ $((COUNT % 2)) -eq 0 ]; then
		let "COUNT++"
		continue
	else
		echo "$COUNT"
		let "COUNT++"
	fi
done
