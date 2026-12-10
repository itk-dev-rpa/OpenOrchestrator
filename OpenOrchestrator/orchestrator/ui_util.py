"""This module contains helper functions for automated tests."""

from nicegui import ui
from OpenOrchestrator.orchestrator.input_chips_blur import InputChipsBlur

# A JS sort function for table columns containing datetime strings in the format 'dd-mm-YYYY HH:MM:SS'.
# The strings are rearranged to 'YYYYmmddHH:MM:SS' before comparing.
# Values not starting with a date (e.g. 'N/A', 'Never') are sorted before all dates.
DATETIME_SORT = (
    "(a, b) => {"
    " const k = s => /^\\d{2}-\\d{2}-\\d{4}/.test(s || '') ? s.substr(6,4) + s.substr(3,2) + s.substr(0,2) + s.substr(11,8) : '';"
    " return k(a).localeCompare(k(b));"
    " }"
)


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
