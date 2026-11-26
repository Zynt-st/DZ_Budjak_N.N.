"""Вычисление константных выражений на этапе трансляции."""

import math

from src.parser import ConfigSyntaxError

MIN_BINARY_ARGS = 2
SQRT_ARGS_COUNT = 1
ZERO_NUM = 0


def ensure_number(val, op_name):
    """Проверяет, что аргумент операции является числом."""
    if not isinstance(val, (int, float)):
        raise ConfigSyntaxError(
            f"Операция '{op_name}' принимает только числа"
        )
    return val


def eval_add(args):
    """Вычисляет сумму двух или более чисел."""
    if len(args) < MIN_BINARY_ARGS:
        raise ConfigSyntaxError(
            "Операция '+' требует минимум 2 аргумента"
        )
    nums = [ensure_number(item, "+") for item in args]
    return sum(nums)


def eval_sqrt(args):
    """Вычисляет квадратный корень числа."""
    if len(args) != SQRT_ARGS_COUNT:
        raise ConfigSyntaxError(
            "Функция 'sqrt' требует ровно 1 аргумент"
        )
    num = ensure_number(args[0], "sqrt")
    if num < ZERO_NUM:
        raise ConfigSyntaxError(
            "Функция 'sqrt' не определена для отрицательных чисел"
        )
    res = math.sqrt(num)
    return int(res) if res.is_integer() else res


def eval_max(args):
    """Находит максимум среди чисел или элементов массива."""
    if len(args) == SQRT_ARGS_COUNT and isinstance(args[0], list):
        items = args[0]
        if not items:
            raise ConfigSyntaxError(
                "Функция 'max' не может применяться к пустому массиву"
            )
        nums = [ensure_number(item, "max") for item in items]
        return max(nums)
    if len(args) < MIN_BINARY_ARGS:
        raise ConfigSyntaxError(
            "Функция 'max' требует минимум 2 числа или 1 массив"
        )
    nums = [ensure_number(item, "max") for item in args]
    return max(nums)


def eval_expr(op, raw_args, env):
    """Вычисляет префиксное константное выражение."""
    args = [evaluate_node(arg, env) for arg in raw_args]
    if op == "+":
        return eval_add(args)
    if op == "sqrt":
        return eval_sqrt(args)
    if op == "max":
        return eval_max(args)
    raise ConfigSyntaxError(f"Неизвестная операция '{op}'")


def evaluate_node(node, env):
    """Рекурсивно вычисляет узел AST в конкретное значение."""
    if isinstance(node, (int, float)):
        return node
    kind = node[0]
    if kind == "ref":
        name = node[1]
        if name not in env:
            raise ConfigSyntaxError(
                f"Необъявленная константа '{name}'"
            )
        return env[name]
    if kind == "array":
        return [evaluate_node(item, env) for item in node[1]]
    if kind == "expr":
        return eval_expr(node[1], node[2], env)
    raise ConfigSyntaxError(f"Неизвестный узел AST: {kind}")


def evaluate_program(statements):
    """Выполняет программу и возвращает константы и значения."""
    constants = {}
    values = []
    for stmt in statements:
        if isinstance(stmt, tuple) and stmt[0] == "var":
            name, val_node = stmt[1], stmt[2]
            constants[name] = evaluate_node(val_node, constants)
        else:
            values.append(evaluate_node(stmt, constants))
    return constants, values
