#!/bin/bash

OLD_PATH="/var/lib/mysql/data"
NEW_PATH="/mnt/ssd/mysql"

sed -i "s|${OLD_PATH}|${NEW_PATH}|g" "settings.php"
