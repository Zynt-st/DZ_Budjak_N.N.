"""Модульные тесты для транслятора конфигурационного языка."""

import os
import unittest
import xml.etree.ElementTree as element_tree

from src.cli import read_source_file, translate_text
from src.evaluator import evaluate_program
from src.parser import ConfigSyntaxError, parse_text

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
EXAMPLES_DIR = os.path.join(TESTS_DIR, "examples")


def eval_source(source):
    """Разбирает и вычисляет исходный текст конфигурации."""
    return evaluate_program(parse_text(source))


class LexerAndValuesTests(unittest.TestCase):
    """Проверка чисел, комментариев и массивов с вложенностью."""

    def test_hex_numbers(self):
        """Шестнадцатеричные числа в разных регистрах разбираются."""
        _, vals = eval_source("0x0 0x1A 0Xff")
        self.assertEqual(vals, [0, 26, 255])

    def test_single_line_comments(self):
        """Однострочные комментарии с символом % игнорируются."""
        src = "% Первый комментарий\n0x10 % Хвостовой комментарий\n"
        _, vals = eval_source(src)
        self.assertEqual(vals, [16])

    def test_empty_and_flat_array(self):
        """Пустые и одномерные массивы корректно разбираются."""
        _, vals = eval_source("({ }) ({ 0x01, 0x02, 0x03 })")
        self.assertEqual(vals, [[], [1, 2, 3]])

    def test_nested_arrays(self):
        """Многоуровневая вложенность массивов сохраняется."""
        src = "({ 0x01, ({ 0x02, ({ 0x03, 0x04 }) }) })"
        _, vals = eval_source(src)
        self.assertEqual(vals, [[1, [2, [3, 4]]]])


class ConstantsAndExpressionsTests(unittest.TestCase):
    """Проверка объявления констант и префиксных вычислений."""

    def test_var_declaration_and_add(self):
        """Константы объявляются и складываются в префиксной форме."""
        src = "var BASE 0x0A;\n$[+ BASE 1]"
        consts, vals = eval_source(src)
        self.assertEqual(consts, {"BASE": 10})
        self.assertEqual(vals, [11])

    def test_sqrt_function(self):
        """Функция sqrt вычисляет целый и дробный корни."""
        _, vals = eval_source("$[sqrt 0x10] $[sqrt 0x02]")
        self.assertEqual(vals[0], 4)
        self.assertAlmostEqual(vals[1], 2 ** 0.5)

    def test_max_function_args_and_array(self):
        """Функция max работает со списком аргументов и с массивом."""
        src = "var ARR ({ 0x05, 0x19, 0x0F });\n$[max 0x02 0x09] $[max ARR]"
        _, vals = eval_source(src)
        self.assertEqual(vals, [9, 25])

    def test_nested_expressions_in_arrays(self):
        """Вложенные выражения внутри массивов вычисляются."""
        src = (
            "var STEP 0x04;\n"
            "({ $[+ STEP $[sqrt 0x10]], $[max 0x01 $[+ STEP 2]] })"
        )
        _, vals = eval_source(src)
        self.assertEqual(vals, [[8, 6]])


class ErrorHandlingTests(unittest.TestCase):
    """Проверка выявления синтаксических и семантических ошибок."""

    def test_invalid_syntax(self):
        """Некорректные лексемы и незакрытые скобки вызывают ошибку."""
        for bad in ("var low 0x01;", "({ 0x01, 0x02", "var X 0x01"):
            with self.assertRaises(ConfigSyntaxError):
                eval_source(bad)

    def test_unknown_constant(self):
        """Обращение к необъявленной константе вызывает ошибку."""
        with self.assertRaises(ConfigSyntaxError):
            eval_source("$[+ UNKNOWN 1]")

    def test_invalid_operation_args(self):
        """Неверное число или тип аргументов операций вызывают ошибку."""
        bad_cases = (
            "$[+ 0x01]",
            "$[sqrt 0x04 0x09]",
            "$[max ({ })]",
            "$[+ ({ 0x01 }) 1]",
        )
        for bad in bad_cases:
            with self.assertRaises(ConfigSyntaxError):
                eval_source(bad)

    def test_missing_input_file(self):
        """Отсутствующий входной файл вызывает ошибку."""
        with self.assertRaises(ConfigSyntaxError):
            read_source_file("nonexistent_config_file.cfg")


class XmlAndExamplesTests(unittest.TestCase):
    """Проверка генерации XML и трёх предметных примеров."""

    def test_xml_structure(self):
        """Выходной текст является валидным XML с нужными тегами."""
        xml_text = translate_text("var PORT 0x50;\n({ $[+ PORT 1], 0xFF })")
        root = element_tree.fromstring(xml_text)
        self.assertEqual(root.tag, "config")
        const_el = root.find("const")
        self.assertEqual(const_el.attrib["name"], "PORT")
        self.assertEqual(const_el.find("number").text, "80")

    def test_domain_examples(self):
        """Все 3 конфигурационных примера успешно транслируются в XML."""
        files = ("server_config.cfg", "game_balance.cfg", "iot_sensors.cfg")
        for fname in files:
            path = os.path.join(EXAMPLES_DIR, fname)
            xml_text = translate_text(read_source_file(path))
            root = element_tree.fromstring(xml_text)
            self.assertEqual(root.tag, "config")


if __name__ == "__main__":
    unittest.main()
