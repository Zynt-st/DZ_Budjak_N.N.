# Транслятор учебного конфигурационного языка в XML (Вариант №6)

## 1. Общее описание

Инструмент командной строки на языке Python для трансляции текста из учебного конфигурационного языка (Вариант №6) в выходной формат **XML**. Входной текст читается из файла, путь к которому передаётся ключом командной строки (`-i` / `--input`), а результирующий XML выводится в стандартный поток вывода (`stdout`). При обнаружении синтаксических или семантических ошибок выводятся информативные сообщения в `stderr`.

Для синтаксического анализа используется специализированная библиотека комбинаторов парсеров **`pyparsing`**.

### Поддерживаемый синтаксис (Вариант №6)

- **Однострочные комментарии:** `% Это однострочный комментарий`
- **Числа (шестнадцатеричные):** `0[xX][0-9a-fA-F]+` (например, `0x1A`, `0xFF`, `0x1F90`)
- **Массивы (с поддержкой вложенности):** `({ значение, значение, ... })`
- **Имена констант:** `[A-Z]+`
- **Объявление константы на этапе трансляции:** `var ИМЯ значение;`
- **Константные выражения (префиксная форма):** `$[операция аргументы...]`
  - Сложение: `$[+ A 1]`
  - Квадратный корень: `$[sqrt 0x10]`
  - Максимум (по числам или массиву): `$[max 0x05 0x10]` или `$[max ARR]`

### Структура проекта

```text
DZ/
├── src/
│   ├── __init__.py
│   ├── parser.py           # Грамматика и синтаксический разбор (pyparsing)
│   ├── evaluator.py        # Вычисление констант и префиксных выражений
│   ├── xml_writer.py       # Сериализация результата в формат XML
│   └── cli.py              # Обработка ключей командной строки и точка входа
├── tests/
│   ├── examples/
│   │   ├── server_config.cfg   # Пример 1: сетевой веб-сервер
│   │   ├── game_balance.cfg    # Пример 2: игровой баланс персонажа
│   │   └── iot_sensors.cfg     # Пример 3: промышленные IoT-датчики
│   └── test_translator.py  # Модульные тесты всех конструкций (unittest)
├── run.bat                 # Скрипт запуска и тестирования (Windows)
├── run.sh                  # Скрипт запуска и тестирования (Linux/macOS)
├── requirements.txt        # Зависимости (pyparsing)
├── README.md
└── .gitignore
```

## 2. Описание всех функций и настроек

### Параметры командной строки (`src/cli.py`)

| Ключ | Описание |
| --- | --- |
| `-i <путь>`, `--input <путь>` | Обязательный параметр: путь к входному файлу на учебном конфигурационном языке |

### Модули и функции

- **`src/parser.py`**:
  - `build_grammar()` — конструирует грамматику языка на базе `pyparsing` (`Regex`, `Keyword`, `Forward`, `DelimitedList`).
  - `parse_text(source)` — выполняет полный разбор входного текста и генерирует `ConfigSyntaxError` с номером строки и столбца при ошибках.
- **`src/evaluator.py`**:
  - `evaluate_program(statements)` — обходит AST, сохраняет объявленные через `var` константы в таблицу символов и вычисляет итоговые значения.
  - `evaluate_node(node, env)` — рекурсивно вычисляет числа, вложенные массивы, ссылки на константы и префиксные выражения.
  - `eval_add(args)`, `eval_sqrt(args)`, `eval_max(args)` — реализуют константные операции `+`, `sqrt()` и `max()`.
- **`src/xml_writer.py`**:
  - `build_xml_tree(constants, values)` — строит дерево `xml.etree.ElementTree` с корневым тегом `<config>`, тегами `<const name="...">`, `<number>` и `<array><item>...</item></array>`.
  - `to_xml_string(constants, values)` — форматирует дерево с отступами и XML-заголовком UTF-8.
- **`src/cli.py`**:
  - `parse_cli_args(argv)` — разбирает аргументы командной строки.
  - `read_source_file(path)` — читает исходный файл конфигурации.
  - `translate_text(source)` — объединяет парсинг, вычисление и генерацию XML.
  - `main(argv)` — точка входа CLI-приложения.

## 3. Описание команд для сборки проекта и запуска тестов

Установка зависимости синтаксического анализатора:

```bash
pip install -r requirements.txt
```

Запуск полного набора модульных тестов (14 тестов покрывают числа, комментарии, вложенные массивы, константы, `+`, `sqrt()`, `max()`, обработку ошибок и все 3 предметных примера):

```bash
# Windows
run.bat test

# Linux / macOS
./run.sh test
```

Запуск транслятора на произвольном файле конфигурации:

```bash
# Windows
run.bat -i путь_к_файлу.cfg

# Linux / macOS
./run.sh -i путь_к_файлу.cfg
```

## 4. Примеры использования (3 предметные области)

### Пример 1. Конфигурация веб-сервера (`tests/examples/server_config.cfg`)

Запуск:
```bash
run.bat -i tests/examples/server_config.cfg
```

Входной файл:
```text
% Конфигурация сетевого веб-сервера и пула соединений
var BASEPORT 0x1F90;
var ADMINPORT $[+ BASEPORT 1];
var WORKERCOUNTS ({ 0x04, 0x08, 0x10 });
var MAXWORKERS $[max WORKERCOUNTS];
var TIMEOUT $[sqrt 0x0900];

% Итоговый вложенный массив параметров сервера
({ 0x50, $[+ BASEPORT 0], ({ $[+ ADMINPORT 0], $[+ MAXWORKERS 0], $[+ TIMEOUT 0] }) })
```

Вывод XML (`stdout`):
```xml
<?xml version="1.0" encoding="UTF-8"?>
<config>
  <const name="BASEPORT">
    <number>8080</number>
  </const>
  <const name="ADMINPORT">
    <number>8081</number>
  </const>
  <const name="WORKERCOUNTS">
    <array>
      <item>4</item>
      <item>8</item>
      <item>16</item>
    </array>
  </const>
  <const name="MAXWORKERS">
    <number>16</number>
  </const>
  <const name="TIMEOUT">
    <number>48</number>
  </const>
  <array>
    <item>80</item>
    <item>8080</item>
    <item>
      <array>
        <item>8081</item>
        <item>16</item>
        <item>48</item>
      </array>
    </item>
  </array>
</config>
```

### Пример 2. Игровой баланс персонажа (`tests/examples/game_balance.cfg`)

Запуск:
```bash
run.bat -i tests/examples/game_balance.cfg
```

Входной файл:
```text
% Конфигурация игрового баланса и характеристик персонажа
var BASEHP 0x64;
var BONUSHP 0x32;
var TOTALHP $[+ BASEHP BONUSHP];
var CRITDAMAGE $[max 0x78 0x96 0xB4];
var SPEED $[sqrt 0x19];

% Матрица уровней сложности и базовых характеристик
({ ({ 0x01, $[+ TOTALHP 0] }), ({ 0x02, $[+ CRITDAMAGE SPEED] }) })
```

### Пример 3. Система промышленных IoT-датчиков (`tests/examples/iot_sensors.cfg`)

Запуск:
```bash
run.bat -i tests/examples/iot_sensors.cfg
```

Входной файл:
```text
% Конфигурация системы промышленных IoT-датчиков
var INTERVAL 0x3C;
var RETRYDELAY $[sqrt 0x90];
var THRESHOLDS ({ 0x1E, 0x32, 0x4B });
var ALERTLIMIT $[+ $[max THRESHOLDS] RETRYDELAY];

% Вектор калибровки каналов и итоговый порог тревоги
({ 0x0A, 0x14, $[+ INTERVAL RETRYDELAY], $[+ ALERTLIMIT 0] })
```
