# Import necessary modules
from __future__ import absolute_import, division, print_function

# -*- coding: utf-8 -*-
import qshot
from qshot.qt.QtGui import QApplication, QIcon
from qshot.qt.QtCore import Qt, QFileInfo, Signal
from qshot.qt.QtGui import (
    QDialog, QVBoxLayout, QPushButton, QHBoxLayout, QCheckBox
)
from qshot.gui.widgets.projectmenu import ProjectMenuButton
import qshot.icons2 as qicons

# Dayu hacks
import os, sys, time
tm = time.time()
sys.path.append(r'C:\qvisten_pipeline\qshot\vendor')
sys.path.append(r'S:\pipeline\qscripts\vendor\python')

os.environ['QT_PREFERRED_BINDING'] = 'PySide2'

import dayu_widgets  # type: ignore
os.environ.pop('QT_PREFERRED_BINDING')

examples_syspath = os.path.dirname(dayu_widgets.__file__)
if examples_syspath not in sys.path:
    sys.path.insert(0, examples_syspath)
from examples import demo  # type: ignore
sys.path.pop(0)
from dayu_widgets import dayu_theme  # type: ignore

from dayu_widgets.label import MLabel
from dayu_widgets.menu_tab_widget import MBlockButtonGroup
from dayu_widgets.button_group import MButtonGroupBase
from dayu_widgets.divider import MDivider
from dayu_widgets.tool_button import MToolButton
from dayu_widgets.browser import MDragFileButton  # Added import

class ProjectDialog(QDialog):
    """
    Dialog for handling project selection via ProjectButton and CSV file drop,
    along with additional options through checkboxes.
    """
    goGoGo = Signal(str)

    def __init__(self, parent=None):
        super(ProjectDialog, self).__init__(parent)
        self.setWindowTitle("OmniDump")
        self.setWindowIcon(qicons.logos.omniplan.QIcon)
        self.setMinimumSize(400, 300)  # Increased height to accommodate checkboxes

        # Initialize layout
        layout = QVBoxLayout(self)

        # Project button
        self.project_button = ProjectMenuButton(self)
        self.project_button.setProject({'code': 'fullgass', 'id': 1476, 'name': 'Klypa'})
        self.project_button.changed.connect(self.set_project)
        layout.addWidget(self.project_button)

        # Actually, we don't need to select the project, but leaving it as is for now
        self.project_button.hide()

        # MDragFileButton for CSV drop
        self.csv_field = MDragFileButton(text="Drop CSV file here")
        self.csv_field.set_dayu_filters([".csv"])  # Restrict to CSV files
        self.csv_field.sig_file_changed.connect(self.set_csv_path)
        layout.addWidget(self.csv_field)

        # Add horizontal row of checkboxes
        self.add_option_checkboxes(layout)

        # OK and Cancel buttons
        button_layout = QHBoxLayout()
        self.ok_button = QPushButton("OK", self)
        self.cancel_button = QPushButton("Cancel", self)
        self.ok_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)

        # Store project and CSV path
        self.project = self.project_button.project
        self.csv_path = None

    def add_option_checkboxes(self, parent_layout):
        """
        Adds a horizontal row of checkboxes with tooltips derived from argparse help texts.
        """
        checkbox_layout = QHBoxLayout()

        # Define options with labels and tooltips
        options = [{
                'label': 'Interactive',
                'tooltip': 'Ask for confirmation before saving to database',
                'attribute': 'interactive',
                'checked': True
            },
            {
                'label': 'Test Run',
                'tooltip': 'Run sync without saving any changes',
                'attribute': 'dry_run'
            },
            #{
            #    'label': 'InstaDeath on Errors',
            #    'tooltip': 'Die immediately on any errors, instead of importing those tasks that don’t have errors',
            #    'attribute': 'strict'
            #},
            {
                'label': 'Use Test Database',
                'tooltip': 'Use test database',
                'attribute': 'testdb'
            },
        ]

        # Create checkboxes and store them as instance attributes
        self.checkboxes = {}
        for option in options:
            cb = QCheckBox(option['label'])
            cb.setToolTip(option['tooltip'])
            cb.setChecked(option.get('checked', False))
            checkbox_layout.addWidget(cb)
            self.checkboxes[option['attribute']] = cb

        # Add stretch to align checkboxes to the left
        checkbox_layout.addStretch()
        parent_layout.addLayout(checkbox_layout)

    def set_project(self, project):
        """Handle project selection from the button."""
        self.project = project

    def set_csv_path(self, path):
        """Handle CSV file selection from the MDragFileButton."""
        self.csv_path = path
        self.csv_field.setText(path.replace('\\', '/'))

    def accept(self):
        """Validate and accept the dialog."""
        if not self.project:
            self.project_button.setStyleSheet("border: 1px solid red;")
            return
        self.project_button.setStyleSheet("")

        if not self.csv_path or not self.csv_path.endswith('.csv'):
            self.csv_field.setStyleSheet("border: 1px solid red;")
            return
        self.csv_field.setStyleSheet("")

        # Construct command based on checkbox states
        csv_path = self.csv_path
        script = os.path.normpath(qshot.ROOT + '/programs/omniplan/import_omniplan_tasks.py')
        command = 'C:\Python37\python.exe "{script}" "{csv_path}"'.format(**locals())
        selected_args = []

        # Map checkbox attributes to argparse flags
        arg_mapping = {
            'interactive': '-interactive',
            'dry_run': '-dry_run',
            #'strict': '-strict',
            'testdb': '-testdb'
        }

        for attr, flag in arg_mapping.items():
            if self.checkboxes[attr].isChecked():
                selected_args.append(flag)

        if selected_args:
            command += ' ' + ' '.join(selected_args)

        self.constructed_command = command  # Store the command for later use
        self.goGoGo.emit(command)

def commandline(command):
    """Standalone function for processing the constructed command."""
    import subprocess
    try:
        # Execute the constructed command
        subprocess.run('start ' + command, check=True, shell=True)
    except subprocess.CalledProcessError as e:
        print(repr(e))

def main(parent):
    if not qshot._PY3:
        QtGui.QMessageBox.information(
            parent, 'OmniPlan Import',
            'OmniPlan Import is not supported in Python 2',
        )
        return

    dialog = ProjectDialog(parent)
    dialog.goGoGo.connect(commandline)
    return dialog

if __name__ == "__main__":
    app = QApplication([])
    from qshot.qt.style import applyStyle
    applyStyle()
    dialog = main(None)
    dialog.show()
    app.exec_()
