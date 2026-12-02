read -p "Введите вес в кг: " WEIGHT
read -p "Введите рост в сантиметрах: " HEIGHT

BMI=$((WEIGHT*10000/(HEIGHT*HEIGHT)))

echo "Рассчитанный bmi: $BMI"
