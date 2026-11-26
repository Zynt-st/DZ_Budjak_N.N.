"""CLI-инструмент трансляции учебного языка в XML (Вариант 6)."""

import argparse
import os
import sys

from src.evaluator import evaluate_program
from src.parser import ConfigSyntaxError, parse_text
from src.xml_writer import to_xml_string


def parse_cli_args(argv=None):
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Транслятор учебного конфигурационного языка в XML."
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="путь к входному файлу конфигурации",
    )
    return parser.parse_args(argv)


def translate_text(source):
    """Преобразует текст учебного языка в XML-строку."""
    statements = parse_text(source)
    constants, values = evaluate_program(statements)
    return to_xml_string(constants, values)


def read_source_file(path):
    """Читает входной файл в кодировке UTF-8."""
    if not os.path.isfile(path):
        raise ConfigSyntaxError(f"Входной файл '{path}' не найден")
    with open(path, "r", encoding="utf-8") as file:
        return file.read()


def main(argv=None):
    """Точка входа CLI-приложения."""
    args = parse_cli_args(argv)
    try:
        source = read_source_file(args.input)
        xml_output = translate_text(source)
    except (ConfigSyntaxError, OSError) as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        sys.exit(1)
    print(xml_output)


if __name__ == "__main__":
    main()
