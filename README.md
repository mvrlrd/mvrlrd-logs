# mvrlrd-logs

CLI утилита для просмотра и фильтрации plaintext логов с поддержкой AND/OR фильтров, regex, live tail и подсветкой временных разрывов.

## Установка

```bash
# Через pip (рекомендуется)
pip install git+https://github.com/mvrlrd/mvrlrd-logs.git

# Или через pipx (для глобальной установки CLI)
pipx install git+https://github.com/mvrlrd/mvrlrd-logs.git

# Или локально из исходников
git clone https://github.com/mvrlrd/mvrlrd-logs.git
cd mvrlrd-logs
pip install -e .
```

## Использование

```bash
logview <файл> [опции]
```

### Базовая фильтрация

```bash
# Найти все строки с "ERROR"
logview app.log --filter "ERROR"
logview app.log -f "ERROR"

# Case-insensitive поиск
logview app.log --filter "error" -i
```

### AND логика (все условия должны совпасть)

```bash
# Строки содержащие И "ERROR" И "database"
logview app.log --filter "ERROR" --filter "database"
logview app.log -f "ERROR" -f "database"
```

### OR логика (любое из условий)

```bash
# Строки содержащие "ERROR" ИЛИ "WARNING"
logview app.log --or "ERROR" --or "WARNING"
logview app.log -o "ERROR" -o "WARNING"
```

### Комбинация AND и OR

```bash
# (ERROR ИЛИ WARNING) И user_id
logview app.log --or "ERROR" --or "WARNING" --filter "user_id"
```

### Исключение строк

```bash
# ERROR, но не DEBUG
logview app.log --filter "ERROR" --exclude "DEBUG"
logview app.log -f "ERROR" -e "DEBUG"
```

### Regex паттерны

```bash
# Найти user_123, user_456 и т.д.
logview app.log --regex "user_\d+"
logview app.log -r "user_\d+"

# Несколько regex
logview app.log -r "user_\d+" -r "session_[a-f0-9]+"
```

### Live tail (как tail -f)

```bash
# Следить за файлом в реальном времени
logview app.log --follow
logview app.log -F

# С фильтрами
logview app.log --follow --filter "ERROR"
```

### Временные разрывы

Показывает разделитель между строками, если между ними прошло больше N секунд. Полезно для понимания, что события разнесены во времени.

```bash
# Разделитель при паузе > 1 секунды
logview app.log --filter "ERROR" --gap 1
logview app.log -f "ERROR" -g 1

# Разделитель при паузе > 500мс
logview app.log --gap 0.5
```

Пример вывода:
```
12-25 10:19:03.226 D topic: event 1
12-25 10:19:03.227 D topic: event 2
──────────────────── [2.3s] ────────────────────
12-25 10:19:05.500 D topic: event 3
──────────────────── [1m 5s] ────────────────────
12-25 10:20:10.100 D topic: event 4
```

### Номера строк

```bash
logview app.log --filter "ERROR" --line-numbers
logview app.log -f "ERROR" -n
```

### Отключение цвета

```bash
# Явно отключить
logview app.log --filter "ERROR" --no-color

# Или через переменную окружения
NO_COLOR=1 logview app.log --filter "ERROR"
```

Цвет автоматически отключается при перенаправлении в файл или pipe.

## Все опции

| Опция | Короткая | Описание |
|-------|----------|----------|
| `--filter` | `-f` | AND фильтр (можно несколько) |
| `--or` | `-o` | OR фильтр (можно несколько) |
| `--exclude` | `-e` | Исключить строки с паттерном |
| `--regex` | `-r` | Regex паттерн |
| `--follow` | `-F` | Следить за файлом (tail -f) |
| `--ignore-case` | `-i` | Игнорировать регистр |
| `--line-numbers` | `-n` | Показывать номера строк |
| `--gap` | `-g` | Разделитель при временном разрыве (секунды) |
| `--no-color` | | Отключить цветной вывод |

## Поддерживаемые форматы timestamp

Для работы `--gap` поддерживаются форматы:

- Android logcat: `12-25 10:19:03.226`
- ISO: `2024-01-15 10:00:01` или `2024-01-15T10:00:01`
- Время: `10:00:01.123` или `10:00:01`

## Примеры для Android logcat

```bash
# Фильтр по тегу и уровню
logview logcat.txt --filter "MyApp" --or "ERROR" --or "WARNING"

# MQTT сообщения с разрывами > 1 сек
logview logcat.txt --filter "topic" --gap 1

# Исключить спам
logview logcat.txt --filter "MyApp" --exclude "VERBOSE" --exclude "chatty"
```

## Требования

- Python 3.8+
- Только стандартная библиотека (без внешних зависимостей)

## Лицензия

MIT
