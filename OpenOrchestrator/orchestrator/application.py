"""This module is the entry point for the Orchestrator app. It contains a single class
that when created starts the application."""

import socket

from nicegui import ui, app

from OpenOrchestrator.database import db_util
from OpenOrchestrator.orchestrator.tabs.trigger_tab import TriggerTab
from OpenOrchestrator.orchestrator.tabs.settings_tab import SettingsTab
from OpenOrchestrator.orchestrator.tabs.logging_tab import LoggingTab
from OpenOrchestrator.orchestrator.tabs.jobs_tab import JobsTab
from OpenOrchestrator.orchestrator.tabs.constants_tab import ConstantTab
from OpenOrchestrator.orchestrator.tabs.queue_tab import QueueTab
from OpenOrchestrator.orchestrator.tabs.schedulers_tab import SchedulerTab


# UI elements are created in _build_ui, which NiceGUI calls as the root page function.
# pylint: disable=too-many-instance-attributes, attribute-defined-outside-init
class Application():
    """The main application of Orchestrator.
    It contains a header and the four tabs of the application.
    """
    def __init__(self, port: int | None = None, show: bool = True) -> None:
        app.on_exception(lambda exc: ui.notify(exc, type='negative'))
        ui.run(self._build_ui, title="Orchestrator", favicon='🤖', native=False, port=port or get_free_port(), reload=False, show=show)

    def _build_ui(self) -> None:
        """Build the page. Used as the root function of the NiceGUI app."""
        with ui.header():
            with ui.tabs() as self.tabs:
                ui.tab('Triggers').props("auto-id=trigger_tab")
                ui.tab('Queues').props("auto-id=queues_tab")
                ui.tab('Schedulers').props("auto-id=schedulers_tab")
                ui.tab('Jobs').props("auto-id=jobs_tab")
                ui.tab('Logs').props("auto-id=logs_tab")
                ui.tab('Constants').props("auto-id=constants_tab")
                ui.tab('Settings').props("auto-id=settings_tab")

            ui.space()
            ui.button(icon="contrast", on_click=ui.dark_mode().toggle)
            ui.button(icon='refresh', on_click=self.update_tab).props("auto-id=refresh_button")

        with ui.tab_panels(self.tabs, value='Settings', on_change=self.update_tab).classes('w-full') as self.tab_panels:
            self.t_tab = TriggerTab('Triggers')
            self.j_tab = JobsTab("Jobs", self.on_job_click)
            self.l_tab = LoggingTab("Logs")
            self.q_tab = QueueTab("Queues")
            self.c_tab = ConstantTab("Constants")
            self.s_tab = SchedulerTab("Schedulers")
            SettingsTab('Settings')

        self._define_on_close()

        ui.timer(10, self.update_tab)

    def update_tab(self):
        """Update the date in the currently selected tab."""
        if not db_util.is_connected():
            return

        match self.tab_panels.value:
            case 'Triggers':
                self.t_tab.update()
            case 'Queues':
                self.q_tab.update()
            case 'Jobs':
                self.j_tab.update()
            case 'Logs':
                self.l_tab.update()
            case 'Schedulers':
                self.s_tab.update()
            case 'Constants':
                self.c_tab.update()

    def _define_on_close(self) -> None:
        """Tell the browser to ask for confirmation before leaving the page."""
        ui.add_body_html('''
            <script>
                window.addEventListener("beforeunload", (event) => event.preventDefault());
            </script>
            ''')

    def on_job_click(self, job_id: str):
        """Used by JobTab to update and switch to logging tab.

        Args:
            job_id: Job selected when switching to Logging tab.
        """
        self.l_tab.current_job_id = job_id
        self.l_tab.update()
        self.tabs.set_value('Logs')


def get_free_port():
    """Get a free port by creating a new socket and bind it
    on port 0 allowing the os to select the port.
    https://docs.python.org/3/library/socket.html#socket.create_connection

    Returns:
        A port number that should be free to use.
    """
    with socket.socket() as sock:
        sock.bind(("", 0))
        port = sock.getsockname()[1]

    return port


if __name__ in {'__main__', '__mp_main__'}:
    Application()
