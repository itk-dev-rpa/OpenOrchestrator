"""This module contains helper functions for automated tests."""

from nicegui import ui
from OpenOrchestrator.orchestrator.input_chips_blur import InputChipsBlur


def datetime_format(empty_text: str = "N/A") -> str:
    """Get a JS format function for table columns containing ISO 8601 datetime strings.
    The function displays 'YYYY-mm-ddTHH:MM:SS' as 'dd-mm-YYYY HH:MM:SS'.
    The string is sliced instead of parsed to avoid timezone conversions in the browser.

    Args:
        empty_text: The text to display if the value is empty.

    Returns:
        The JS function as a string to be used as ':format' on a table column.
    """
    return f"value => value ? value.substr(8,2) + '-' + value.substr(5,2) + '-' + value.substr(0,4) + ' ' + value.substr(11,8) : '{empty_text}'"


def set_automation_ids(container, prefix: str):
    """Set automation ids for automated tests.
    Iterate though all attributes of the container and set 'auto-id'
    on any ui-elements.

    Args:
        container: The object that contains a number of ui-elements.
        prefix: The prefix to add to the automation ids for all elements.
    """
    for name, obj in container.__dict__.items():
        if isinstance(obj, (ui.button, ui.input, ui.checkbox, ui.number, ui.table, ui.tab, ui.select, ui.input_chips, InputChipsBlur, ui.label, ui.code)):
            obj.props(f"auto-id={prefix}_{name}")
