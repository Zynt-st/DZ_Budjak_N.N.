"""Синтаксический анализатор на базе библиотеки pyparsing."""

import pyparsing as pp

pp.ParserElement.enable_packrat()

HEX_BASE = 16


class ConfigSyntaxError(Exception):
    """Исключение при синтаксической или семантической ошибке."""


def parse_hex_token(tokens):
    """Преобразует шестнадцатеричный литерал в целое число."""
    return int(tokens[0], HEX_BASE)


def parse_dec_token(tokens):
    """Преобразует десятичный токен внутри выражения в число."""
    return int(tokens[0])


def make_array_node(tokens):
    """Создаёт узел массива из разобранных элементов."""
    return ("array", list(tokens))


def make_expr_node(tokens):
    """Создаёт узел константного префиксного выражения."""
    op = tokens[0]
    args = list(tokens[1:])
    return ("expr", op, args)


def make_var_node(tokens):
    """Создаёт узел объявления константы."""
    return ("var", tokens[0], tokens[1])


def make_ref_node(tokens):
    """Создаёт узел ссылки на константу."""
    return ("ref", tokens[0])


def build_grammar():
    """Формирует грамматику учебного языка Варианта 6."""
    comment = pp.Regex(r"%[^\n]*")
    hex_num = pp.Regex(r"0[xX][0-9a-fA-F]+").set_parse_action(parse_hex_token)
    dec_num = pp.Regex(r"\d+").set_parse_action(parse_dec_token)
    ident = pp.Regex(r"[A-Z]+")

    value = pp.Forward()
    items = pp.Optional(pp.DelimitedList(value))
    array = (
        pp.Literal("({").suppress() + items + pp.Literal("})").suppress()
    ).set_parse_action(make_array_node)

    op = pp.Literal("+") | pp.Keyword("sqrt") | pp.Keyword("max")
    operand = value | dec_num | ident.copy().set_parse_action(make_ref_node)
    expr = (
        pp.Literal("$[").suppress()
        + op
        + pp.OneOrMore(operand)
        + pp.Literal("]").suppress()
    ).set_parse_action(make_expr_node)

    value <<= hex_num | array | expr

    semi = pp.Literal(";").suppress()
    var_decl = (
        pp.Keyword("var").suppress() + ident + value + semi
    ).set_parse_action(make_var_node)

    program = pp.ZeroOrMore(var_decl | value)
    program.ignore(comment)
    return program


GRAMMAR = build_grammar()


def parse_text(source):
    """Разбирает исходный текст и возвращает список узлов AST."""
    try:
        parsed = GRAMMAR.parse_string(source, parse_all=True)
        return list(parsed)
    except pp.ParseBaseException as err:
        msg = (
            f"Синтаксическая ошибка (строка {err.lineno}, "
            f"столбец {err.col}): {err.msg}"
        )
        raise ConfigSyntaxError(msg) from err
