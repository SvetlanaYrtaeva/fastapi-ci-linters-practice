# Найденные ошибки и исправления

## 1. Отсутствует импорт
**Было**: Нет `from datetime import datetime`
**Стало**: Добавлен импорт

## 2. Неправильный расчет возраста
**Было**: `self.yob - now.year` (-26 лет)
**Стало**: `now.year - self.yob` (26 лет)

## 3. set_name не работает
**Было**: `self.name = self.name`
**Стало**: `self.name = name`

## 4. set_address не работает
**Было**: `self.address == address` (сравнение)
**Стало**: `self.address = address` (присваивание)

## 5. is_homeless падает
**Было**: `address is None` (нет переменной)
**Стало**: `self.address == ''`
