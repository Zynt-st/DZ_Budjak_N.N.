"""Сериализация вычисленной конфигурации в формат XML."""

import xml.etree.ElementTree as element_tree


def append_value_xml(parent, value):
    """Добавляет число или массив в XML-элемент."""
    if isinstance(value, list):
        arr_el = element_tree.SubElement(parent, "array")
        for item in value:
            item_el = element_tree.SubElement(arr_el, "item")
            append_item_content(item_el, item)
    else:
        num_el = element_tree.SubElement(parent, "number")
        num_el.text = str(value)


def append_item_content(item_el, item):
    """Заполняет элемент массива вложенным массивом или числом."""
    if isinstance(item, list):
        append_value_xml(item_el, item)
    else:
        item_el.text = str(item)


def build_xml_tree(constants, values):
    """Формирует корневой XML-элемент конфигурации."""
    root = element_tree.Element("config")
    for name, val in constants.items():
        const_el = element_tree.SubElement(root, "const", name=name)
        append_value_xml(const_el, val)
    for val in values:
        append_value_xml(root, val)
    return root


def to_xml_string(constants, values):
    """Возвращает отформатированную XML-строку конфигурации."""
    root = build_xml_tree(constants, values)
    element_tree.indent(root, space="  ")
    body = element_tree.tostring(root, encoding="unicode")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + body
