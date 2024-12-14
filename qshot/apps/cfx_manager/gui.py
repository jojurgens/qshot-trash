# -*- coding: utf-8-*-
from __future__ import annotations

import sys
from typing import Union as un, Optional as op
import webbrowser

import qshot
from qshot.qt.all import *
import qshot.qt.all as qt
import qshot.qt.qtwidgets2 as qtw
from qshot import icons2 as qicons
from qshot.gui.sidebar.sidebar_seqlist2 import SeqBrowser
from qshot.apps.cfx_manager import __version__
if False:
    from qshot.api.cache import CachedProject
    import qshot.apps.cfx_manager.app


class Config:
    """
    Configuration settings for the CFX Manager GUI.
    """
    assetNameWidth: int = 150
    frustumCheckWidth: int = 70
    batchButtonWidth: int = 40
    shotButtonWidth: int = 50
    # Alternating row colors for better readability
    alternatingColors: list = [QColor('#333333'), QColor('#333333')]

class CfxPresets:
    class CfxPreset:
        def __init__(
            self,
            number: int,
            code: str,
            label: str,
            background_color='',# op[str, tuple[int, int, int]], # rgb, hex or color name to be used in QCOlor
            helptext: str = '',
            foreground_color='',#: op[str, tuple[int, int, int]] = 'black', # rgb, hex or color name to be used in QCOlor
        ):
            self.number = number
            self.code = code
            self.label = label
            self.background_color = background_color
            self.foreground_color = foreground_color
            self.helptext = helptext or label

        def __repr__(self):
            return f'{self.number}: {self.label}'

    # Define all presets here
    presets = [
        CfxPreset(0, 'disabled',  '0: Disabled',      'grey',      ),
        CfxPreset(1, 'minimal',   '1: Minimal setup', 'green',     ),
        CfxPreset(2, 'full',      '2: Full setup',    'red',       ),
        CfxPreset(3, 'racingsim', '3: Racing Sim',    'lightblue', ),
        CfxPreset(4, 'preset4',   '4: Whatever',      'yellow',    ),
        CfxPreset(5, 'preset5',   '5: Something',     'purple',    ),
        CfxPreset(6, 'preset6',   '6: No idea',       'pink',      ),
    ]

    @classmethod
    def get_preset_by_number(cls, number: int) -> CfxPreset:
        for preset in cls.presets:
            if preset.number == number:
                return preset
        return None




class ShotButton(qt.QPushButton):
    """
    Change numbers by
     - Click buttons to increase.
     - Hold down comtrol and click to decrease number
     - Type number or 'x' while mouse is over a shot button
     - Control+Scroll Wheel up or down while mouse is over button
    """
    myButtChanged = qt.Signal(int)

    def __init__(self, parent=None, initialValue=0, shot='', asset='', step='', **buttonArgs):
        """Initialize the ShotButton button with an initial value."""
        super().__init__(parent, **buttonArgs)
        self.value: int = initialValue
        self.shot = shot
        self.asset = asset
        self.step = step

        self._updateButton()

        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._showContextMenu)

        self.clicked.connect(self._cycleValue)
        self.setMouseTracking(True)

    def _updateButton(self) -> None:
        """Update button appearance based on the current value."""
        preset = CfxPresets.get_preset_by_number(self.value)
        if preset:
            self.setText(str(preset.number))
            self._setButtonColor(qt.QColor(preset.background_color), qt.QColor(preset.foreground_color))
            self.setToolTip(
	            f'{self.asset}/{self.step} - {self.shot}\n' +
                preset.helptext + (
                "\n\nChanging numbers:"
                "\n - Click buttons to increase."
                "\n - Control + click to decrease"
                "\n - Type number or 'x'  while mouse is over a shot button"
                "\n - Control+Scroll Wheel up or down while mouse is over button"
                )
            )
        else:
            self.setText(str(self.value))
            self._setButtonColor(qt.QColor("yellow"), qt.QColor("black"))
            self.setToolTip("Unknown value")

        if not self.isEnabled():
            self._setButtonColor(qt.QColor(45, 45, 45), qt.QColor(111, 111, 111))

    def _setButtonColor(self, background_color, text_color):
        """Set the button's background and text colors."""
        palette = self.palette()
        palette.setColor(qt.QPalette.Button, background_color)
        palette.setColor(qt.QPalette.ButtonText, text_color)
        self.setAutoFillBackground(True)
        self.setPalette(palette)
        self.update()

    # doesnt work:
    '''
    #def mouseMoveEvent(self, event: qt.QMouseEvent) -> None:
    #    """
    #    Handle mouse move event to detect hover and change color dynamically.
    #    """
    #    if self.rect().contains(event.pos()):
    #        if not getattr(self, '_hovering', False):  # Detect the start of hover
    #            self._hovering = True
    #         Change numbers by
     - Click buttons to increase.
     - Hold down comtrol and click to decrease number
     - Type number or 'x' while mouse is over a shot button
     - Control+Scroll Wheel up or down while mouse is over button       if self.isEnabled():
    #                brighter_color = self.palette().color(QPalette.Button).lighter(130)
    #                self._setButtonColor(brighter_color, QColor("white"))
    #    else:
    #        if getattr(self, '_hovering', False):  # Detect the end of hover
    #            self._hovering = False
    #            self._updateButton()
    #
    #    super(ShotButton, self).mouseMoveEvent(event)
    #
    #def leaveEvent(self, event: qt.QEvent) -> None:
    #    """
    #    Handle mouse leaving the button area by restoring the original background and text color.
    #    """
    #    self._hovering = False
    #    self._updateButton()
    #    super(ShotButton, self).leaveEvent(event)
    '''

    def setEnabled(self, state: bool) -> None:
        """Override setEnabled to change button style when disabled."""
        super().setEnabled(state)
        if not state:
            palette = self.palette()
            palette.setColor(qt.QPalette.Button, qt.QColor(45, 45, 45))
            palette.setColor(qt.QPalette.ButtonText, qt.QColor(111, 111, 111))
            self.setPalette(palette)

    def _cycleValue(self) -> None:
        """Cycle through the preset values on button click and emit signal."""
        controlKeyDown  = qt.QApplication.keyboardModifiers() == Qt.ControlModifier
        preset_numbers = [preset.number for preset in CfxPresets.presets]
        try:
            current_index = preset_numbers.index(self.value)
            if controlKeyDown:
                next_index = (current_index - 1) % len(preset_numbers)
                if next_index < 0:
                    next_index = 0
            else:
                next_index = (current_index + 1) % len(preset_numbers)
            self.value = preset_numbers[next_index]
        except ValueError:
            self.value = preset_numbers[0]
        self._updateButton()
        self.myButtChanged.emit(self.value)

    def _showContextMenu(self, pos: qt.QPoint) -> None:
        """Show a context menu for setting the button's value."""
        menu = qt.QMenu(self)
        actions = []
        for preset in CfxPresets.presets:
            action_text = f"{preset.number}: {preset.label}"
            action = menu.addAction(action_text)
            actions.append((action, preset.number))

        selected_action = menu.exec_(self.mapToGlobal(pos))
        if selected_action:
            for action, number in actions:
                if action == selected_action:
                    self.setValue(number)
                    break

    def setValue(self, value: int) -> None:
        """Set the button to a specific `value` and emit signal."""
        self.value = value
        self._updateButton()
        self.myButtChanged.emit(self.value)

    def enterEvent(self, event: qt.QEvent) -> None:
        """Handle mouse entering the button area by setting focus."""
        self.setFocus()
        super().enterEvent(event)

    def leaveEvent(self, event: qt.QEvent) -> None:
        """Handle mouse leaving the button area by clearing focus."""
        self.clearFocus()
        super().leaveEvent(event)

    def keyPressEvent(self, event: qt.QKeyEvent) -> None:
        """Listen for key press events to set the button's value."""
        if self.hasFocus():
            key = event.key()
            qtKeys = [Qt.Key_0, Qt.Key_1, Qt.Key_2, Qt.Key_3, Qt.Key_4, Qt.Key_5, Qt.Key_6, Qt.Key_7, Qt.Key_8, Qt.Key_9]
            if Qt.Key_0 <= key <= Qt.Key_9:
                number = qtKeys.index(key)
                self.setValue(number)
            elif key == Qt.Key_X:
                self.setValue(0)
        super().keyPressEvent(event)

    def wheelEvent(self, event: qt.QWheelEvent) -> None:
        """Cycle through preset values using the scroll wheel."""
        if qt.QApplication.keyboardModifiers() == Qt.ControlModifier:
            delta = event.angleDelta().y()
            preset_numbers = [preset.number for preset in CfxPresets.presets]
            try:
                current_index = preset_numbers.index(self.value)
                if delta > 0:  # Scroll up
                    next_index = (current_index - 1) % len(preset_numbers)
                elif delta < 0:  # Scroll down
                    next_index = (current_index + 1) % len(preset_numbers)
                else:
                    next_index = current_index
                self.value = preset_numbers[next_index]
            except ValueError:
                self.value = preset_numbers[0]
            self._updateButton()
            self.myButtChanged.emit(self.value)


_SPACER_COLUMN = 1


class HappyTable(QTableWidget):
    def __init__(self, total_rows, total_columns):
        super().__init__(total_rows, total_columns)
        self.table = self
        self._total_rows = total_rows
        self._total_columns = total_columns

        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)

        # Apply background colors to header and alternating rows
        self._applyColors(total_columns)

        # Adjust header alignment and set column resize modes
        header: qt.QHeaderView = self.table.horizontalHeader()
        for i in range(total_columns):
            header.setSectionResizeMode(i, QHeaderView.Fixed)
            item: qt.QTableWidgetItem = self.table.horizontalHeaderItem(i)
            if item:
                item.setTextAlignment(Qt.AlignCenter)

    def populate(self, qshot_data):
        self.clear()
        if not qshot_data:
            return
        self.data = qshot_data

        # Collect all shot names
        shotnames = []
        for assetdata in qshot_data.values():
            shotnames.extend(assetdata['cloth']['shots'].keys())
        shotnames = sorted(set(shotnames))

        # Recalculate total columns and rows
        total_columns = 1 + 1 + 3 + len(shotnames) + _SPACER_COLUMN
        total_rows = 1
        for asset in qshot_data.values():
            total_rows += len(asset) * 2

        self.setRowCount(total_rows)
        self.setColumnCount(total_columns)

        # Update the header with new shotnames
        headers = ['Asset', 'Frustr Chk', 'Batch', '', '', ''] + [
            s.split('_')[-1] for s in shotnames
        ]
        self.setHorizontalHeaderLabels(headers)

        # Set column widths based on the Config
        self.table.setColumnWidth(0, Config.assetNameWidth)
        self.table.setColumnWidth(1, Config.frustumCheckWidth)
        for i in range(2, 5):
            self.table.setColumnWidth(i, Config.batchButtonWidth)
        for i in range(5, total_columns):
            self.table.setColumnWidth(i, Config.shotButtonWidth)

        # Populate table with asset data
        current_row = 0
        for assetName, assetData in qshot_data.items():
            # Add asset name row
            self._assetNameRow(current_row, assetName)
            current_row += 1

            for step, data in assetData.items():
                # Add asset type, frustum and batch button cells
                self._stepCell(assetName, step, current_row, self._total_columns)
                self._frustumCheckCell(assetName, step, current_row, data)
                self._batchButtons(current_row)

                # Add shot buttons or 'N/A' labels
                for col, shot in enumerate(shotnames):
                    self._shotCell(shot, data, current_row, col, assetName, step)
                current_row += 1

    def _assetNameRow(self, current_row: int, assetName: str) -> None:
        """Create an asset name cell on given row."""
        assetItem = QTableWidgetItem(assetName)
        assetItem.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        font = QFont()
        font.setBold(True)
        assetItem.setFont(font)
        self.table.setItem(current_row, 0, assetItem)
        # Cells in this row can be merged if needed (currently commented out)

    def _stepCell(
        self,
        assetName: str, # The name of the asset.
        step: str, # 'groom' or 'cloth'.
        current_row: int, # The row index to populate.
        total_columns: int # Total number of columns in the table.
        ) -> None:
        """Create an asset type cell and clear other cells in the row."""

        # Indent the asset type for visual hierarchy
        assetItem = QTableWidgetItem('       ' + step)
        assetItem.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.table.setItem(current_row, 0, assetItem)

        # Clear other cells in the row
        for i in range(1, total_columns):
            naItem = QTableWidgetItem('')
            self.table.setItem(current_row, i, naItem)

    def _frustumCheckCell(
            self,
            assetName: str, # The name of the asset
            step: str, # The type of the asset
            current_row: int, # The row index to populate
            data: dict # The data dict for the asset type
        ) -> None:
        """Add a checkbox for the frustum check in the specified cell."""

        # Create and configure the frustum checkbox
        frustumCheck = QCheckBox()
        frustumCheck.setChecked(data['frustum'])
        frustumCheck.stateChanged.connect(
            lambda state, a=assetName, t=step: self.updateFrustum(a, t, state)
        )
        self.table.setCellWidget(current_row, 1, frustumCheck)

    def _batchButtons(self, current_row: int) -> None:
        """Add batch button cells ('X', '1', '2') to the specified row."""
        for i, (label, value) in enumerate([('X', 0), ('1', 1), ('2', 2)]):
            btn = QPushButton(label)
            btn.setFixedWidth(Config.batchButtonWidth)
            # Connect button click to set all shot values in the row
            btn.clicked[bool].connect(
                lambda checked, v=value, r=current_row: self.setAllShotValues(v, r)
            )
            self.table.setCellWidget(current_row, 2 + i, btn)

    def _shotCell(
            self,
            shot: str,
            data: dict, # row sourcedata
            current_row: int,
            col: int,
            assetName: str,
            step: str
        ) -> None:
        """Add a shot button or 'N/A' label to the specified cell."""

        shotValue: Tuple[int, bool] = data['shots'].get(shot, None)
        OFFSET = 1
        color: QColor = Config.alternatingColors[(5 + OFFSET + col) % 2]

        if shotValue is not None:
            # Create a ShotButton button for the shot
            btn = ShotButton(
                self.table, initialValue=shotValue[0],
                shot=shot, asset=assetName, step=step
            )
            btn.setFixedWidth(Config.shotButtonWidth)
            btn.setEnabled(shotValue[1])  # Disable button if not enabled
            # Connect button signal to update shot value
            btn.myButtChanged.connect(
                lambda value, a=assetName, t=step, s=shot:
                    self.updateShotValue(a, t, s, value)
            )
            self.table.setCellWidget(current_row, 5 + OFFSET + col, btn)
        else:
            # If shot is not available, display an empty cell with background color
            naItem: qt.QTableWidgetItem = QTableWidgetItem('')
            naItem.setTextAlignment(Qt.AlignCenter)
            naItem.setBackground(color)
            self.table.setItem(current_row, 5 + OFFSET + col, naItem)

    # ..................................................................................

    def updateFrustum(self, assetName: str, step: str, state: int) -> None:
        """Update the frustum check state for a specific asset and type."""
        self.data[assetName][step]['frustum'] = bool(state)
        print(f"Updated frustum check for {assetName} {step} to {bool(state)}")

    def setAllShotValues(self, value: int, row: int) -> None:
        """Set all shot button values (0, 1, or 2) in the specified row."""
        # Loop over shot buttons in the given row and set their value
        for col in range(5, self.table.columnCount()):
            widget: QWidget = self.table.cellWidget(row, col)
            if isinstance(widget, ShotButton):
                widget.setValue(value)

    def updateShotValue(self, assetName: str, step: str, shotName: str, value: int) -> None:
        """Update the value of a specific shot for an asset. Value is one of 0, 1 or 2."""
        # Update the shot value while preserving its enabled state
        shots: dict = self.data[assetName][step]['shots']
        current_enabled = shots[shotName][1]
        shots[shotName] = (value, current_enabled)
        print(f"{assetName}/{step}/{shotName} = {value}")


    def _applyColors(self, total_columns: int) -> None:
        """
        Apply background colors to the header and alternating rows for better readability.

        :param total_columns: Total number of columns in the table.
        """
        for col in range(total_columns):
            color: QColor = Config.alternatingColors[col % 2]
            for row in range(self.table.rowCount()):
                item: qt.QTableWidgetItem = self.table.item(row, col)
                if item:
                    if row == 0:
                        # Darker color for header row
                        item.setBackground(QColor('#555555'))
                    else:
                        # Alternating colors for other rows
                        item.setBackground(color)



class Dialog(qt.QDialog):
    """
    The main widget for managing CFX assets and their configurations.
    Displays a table with assets, frustum checks, batch buttons, and shot buttons.
    """
    sequenceSelected = qt.Signal(object)
    save = qt.Signal(str, str, dict)
    write = qt.Signal(str, str, dict)
    reset = qt.Signal(str, str, dict)

    def __init__(
            self,
            parent: op[qt.QWidget],
            app: qshot.apps.cfx_manager.app.CFxManager,
            project: CachedProject
        ):
        super().__init__(parent)
        self.app = app
        self.initUI(project)

    def initUI(self, project):
        """
        Set up the user interface, including the table and its properties.
        """
        self.setWindowTitle(
            f"CFX Manager {__version__} (Qshot {qshot.__version__}) - {project['code']}"
        )
        self.resize(1000, 600)

        # Create the table widget
        self.table = HappyTable(0, 0)

        # Set up the SeqBrowser
        self.seqBrowser = SeqBrowser(self)
        self.seqBrowser.setProject(project)
        self.seqBrowser.content.loadListWidget()
        self.seqBrowser.sequencesSelected.connect(self.sequenceSelected)
        self.seqBrowser.setMaximumWidth(275)

        # Set up buttons
        with qtw.HBoxLayout() as buttonLayout:
            qtw.PushButton(
                '  Hjælp!',
                icon = qicons.Icon(r"C:\qvisten_pipeline\qshot\icons\launcher\help-bubble.png").QIcon,
                clicked = lambda: webbrowser.open('https://coda.io/d/Flaklypa-Full-Throttle_d2dFinJ6-Ra/FLA-CFX-pipe_su6ghx0d#_luyiU2kd'),
            )
            buttonLayout.addStretch()  # Spacer

            if qshot._NAVIGATION_HELPER:
                from qshot.apps.cfx_manager.app import CFxManager
                CFxManager.save
                CFxManager.write

            def poof(*x):
                self.write.emit(self.app.project['code'], self.seqname, self.data)
            qtw.PushButton(
                '   Write USDA  ',
                default = True,
                toolTip = 'Writes USDA file and saves to Qshot',
                #clicked = lambda: self.write.emit(self.app.project, self.seqname, self.data)
                clicked = poof
            )
            qtw.PushButton(
                '  Save to Qshot  ',
                toolTip = 'Saves to Qshot without writing no HDA',
                clicked = lambda: self.save.emit(self.app.project['code'], self.seqname, self.data)
            )
            qtw.PushButton(
                ' Reset ',
                toolTip = 'Deletes any previous settings from Qshot database',
                clicked = lambda: self.reset.emit(self.app.project, self.seqname, self.data)
            )
            qtw.PushButton(
                ' Cancel ',
                toolTip = 'Oh, never mind',
                clicked = self.close,
                shortcut = qt.QKeySequence('Esc')
            )

        # Set up layouts
        layout = qt.QHBoxLayout()
        layout.addWidget(self.seqBrowser)

        mainLayout = qt.QVBoxLayout()
        mainLayout.addWidget(self.table)
        mainLayout.addLayout(buttonLayout)

        layout.addLayout(mainLayout)
        self.setLayout(layout)

    def populate(self, seqname, data):
        self.seqname = seqname
        self.data = data
        self.table.populate(data)

    def clear(self):
        self.populate('', [])
