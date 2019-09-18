import sys
try:
    import opentimelineview
except ImportError:
    sys.path.append(r'C:\qvisten_pipeline\python\OpenTimelineIO')
from PySide2 import QtWidgets
import opentimelineview.console as console
import opentimelineview as otioViewWidget
from opentimelineview import settings

import _qshot_bootstrap
_qshot_bootstrap.QT_VERSION = 'PySide2'
from qshot.qt.darkscheme import applyScheme

SHOW_CONSOLE = False
EMBED_CONSOLE = False

class Main(console.Main):
    if EMBED_CONSOLE:
        def __init__(self, adapter_argument_map, *args, **kwargs):
            super(Main, self).__init__(*args, **kwargs)
            self.adapter_argument_map = adapter_argument_map or {}

            self._current_file = None

            # window options
            self.setWindowTitle('OpenTimelineIO Viewer')
            self.resize(1900, 1200)

            # widgets
            self.tracks_widget = QtWidgets.QListWidget(
                parent=self
            )
            self.timeline_widget = otioViewWidget.timeline_widget.Timeline(
                parent=self
            )
            self.details_widget = otioViewWidget.details_widget.Details(
                parent=self
            )
            self.main_widget = QtWidgets.QWidget(self)
            self.main_layout = QtWidgets.QVBoxLayout(self.main_widget)

            #self.otio_root = QtWidgets.QWidget()
            #self.main_layout.addLayout(self.otio_layout)
            #self.otio_layout = QtWidgets.QVBoxLayout(self.otio_root)

            self.splitter = QtWidgets.QSplitter(parent=self)
            self.splitter.addWidget(self.tracks_widget)
            self.splitter.addWidget(self.timeline_widget)
            self.splitter.addWidget(self.details_widget)

            self.splitter.setSizes([100, 700, 300])

            self.main_layout.addWidget(self.splitter)
            self.setCentralWidget(self.main_widget)

            # signals
            self.tracks_widget.itemSelectionChanged.connect(
                self._change_track
            )
            self.timeline_widget.selection_changed.connect(
                self.details_widget.set_item
            )

            self.setStyleSheet(settings.VIEW_STYLESHEET)

    def load_timeline(self, timeline):
        self.setWindowTitle('OpenTimelineIO View: "{}"'.format(timeline.name))
        self.details_widget.set_item(None)
        self.tracks_widget.clear()

        self.timeline_widget.set_timeline(timeline)
        self.tracks_widget.setVisible(False)

def main(timeline):
    application = QtWidgets.QApplication([])

    window = Main(None, None, None)
    font = window.details_widget.font
    font.setPointSize(10)
    window.details_widget.setFont(font)

    if EMBED_CONSOLE:
        import qshot.qt.tank.console_standalone as shotgun_console
        console_widget = shotgun_console.OtioConsole(window, timeline)
        with open(r'c:\qvisten_pipeline\qshot-dev\qshot\qt\tank\console\style.qss', 'r') as f:
            css = f.read()
        console_widget.setStyleSheet(css)
        console_widget.tabs.add_tab('Script 1')
        window.main_layout.addWidget(console_widget)
        window.splitter.resize(1000, 500)

    elif SHOW_CONSOLE:
        import qshot.qt.tank.console_standalone as shotgun_console
        console_widget = shotgun_console.ConsoleWindow(window,
                                                       console_class = shotgun_console.OtioConsole,
                                                       timeline=timeline)
        with open(r'c:\qvisten_pipeline\qshot-dev\qshot\qt\tank\console\style.qss', 'r') as f:
            css = f.read()
        console_widget.setStyleSheet(css)
    #window.main_layout.addWidget(console_widget)

    window.load_timeline(timeline)

    applyScheme(window)
    window.center()
    window.resize(1000, 800)
    window.show()
    if not EMBED_CONSOLE and SHOW_CONSOLE:
        console_widget.show()
        console_widget.raise_()
    else:
        window.raise_()
    application.exec_()


if __name__ == '__main__':
    main()
