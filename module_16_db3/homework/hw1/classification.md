## Типы связей между таблицами в схеме

![](../img/cinema_schema_diagram.png)

| Тип связи     | Таблица 1        | Таблица 2 |
|---------------|------------------|-----------|
| Many-to-One  | movie_direction | director  |
| Many-to-One  | movie_direction | movie     |
| Many-to-One  | movie_cast      | actors    |
| Many-to-One  | movie_cast      | movie     |
| Many-to-One  | oscar_awarded   | movie     |