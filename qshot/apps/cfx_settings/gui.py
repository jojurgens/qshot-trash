import sys
from typing import Dict, Tuple

# Add the project-specific path to sys.path for module imports
sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-beta\qshot')

from qshot.qt.all import *
import qshot.qt.all as qt
from qshot.apps.cfx_settings import reader
from qshot.apps.cfx_settings import data as ddata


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



class MyButt(qt.QPushButton):
    myButtChanged = qt.Signal(int)

    def __init__(self, parent, initialValue=0, **kwargs):
        """
        Initialize the MyButt button with an initial value.
reader
        :param parent: The parent QWidget.
        :param initialValue: The starting value of the button.
        :param kwargs: Additional keyword arguments for QPushButton.
        """
        super(MyButt, self).__init__(parent, **kwargs)
        self.value: int = initialValue
        self._updateButton()

        self.setContextMenuPolicy(qt.Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._showContextMenu)

        self.clicked.connect(self._cycleValue)
        self.setMouseTracking(True)

    def _updateButton(self) -> None:
        """
        Update button appearance based on the current value.
        """
        if self.value == 0:
            self.setText("X")
            self._setButtonColor(QColor("grey"), QColor("black"))
            self.setToolTip("Disabled")
        elif self.value == 1:
            self.setText("1")
            self._setButtonColor(QColor("green"), QColor("black"))
            self.setToolTip("Minimal")
        elif self.value == 2:
            self.setText("2")
            self._setButtonColor(QColor("red"), QColor("black"))
            self.setToolTip("Full")

        if not self.isEnabled():
            self._setButtonColor(QColor(45, 45, 45), QColor(111, 111, 111))

    def _setButtonColor(self, background_color, text_color):
        """
        Set the button's background and text colors.
        """
        palette = self.palette()
        palette.setColor(QPalette.Button, background_color)
        palette.setColor(QPalette.ButtonText, text_color)
        self.setAutoFillBackground(True)
        self.setPalette(palette)
        self.update()

    # doesnt work:
    '''
    def mouseMoveEvent(self, event: qt.QMouseEvent) -> None:
        """
        Handle mouse move event to detect hover and change color dynamically.
        """
        if self.rect().contains(event.pos()):
            if not getattr(self, '_hovering', False):  # Detect the start of hover
                self._hovering = True
                if self.isEnabled():
                    brighter_color = self.palette().color(QPalette.Button).lighter(130)
                    self._setButtonColor(brighter_color, QColor("white"))
        else:
            if getattr(self, '_hovering', False):  # Detect the end of hover
                self._hovering = False
                self._updateButton()

        super(MyButt, self).mouseMoveEvent(event)

    def leaveEvent(self, event: qt.QEvent) -> None:
        """
        Handle mouse leaving the button area by restoring the original background and text color.
        """
        self._hovering = False
        self._updateButton()
        super(MyButt, self).leaveEvent(event)
    '''

    def setEnabled(self, state: bool) -> None:
        """
        Override setEnabled to change button style when disabled.

        :param state: The enabled state.
        """
        super(MyButt, self).setEnabled(state)
        if not state:
            palette = self.palette()
            palette.setColor(QPalette.Button, QColor(45, 45, 45))
            palette.setColor(QPalette.ButtonText, QColor(111, 111, 111))
            self.setPalette(palette)

    def _cycleValue(self) -> None:
        """
        Cycle through the values 0, 1, 2 on button click and emit signal.
        """
        self.value = (self.value + 1) % 3
        self._updateButton()
        self.myButtChanged.emit(self.value)

    def _showContextMenu(self, pos: qt.QPoint) -> None:
        """
        Show a context menu for setting the button's value.

        :param pos: Position where the context menu is requested.
        """
        menu = qt.QMenu(self.parent())

        disabledAction = menu.addAction("0: Disabled")
        minimalAction = menu.addAction("1: Minimal")
        fullAction = menu.addAction("2: Full")

        action = menu.exec_(self.mapToGlobal(pos))

        if action == disabledAction:
            self.setValue(0)
        elif action == minimalAction:
            self.setValue(1)
        elif action == fullAction:
            self.setValue(2)

    def setValue(self, value: int) -> None:
        """
        Set the button to a specific value and emit signal.

        :param value: The value to set (0, 1, or 2).
        """
        self.value = value
        self._updateButton()
        self.myButtChanged.emit(self.value)

    def enterEvent(self, event: qt.QEvent) -> None:
        """
        Handle mouse entering the button area by setting focus.

        :param event: The enter event.
        """
        self.setFocus()
        super(MyButt, self).enterEvent(event)

    def leaveEvent(self, event: qt.QEvent) -> None:
        """
        Handle mouse leaving the button area by clearing focus.

        :param event: The leave event.
        """
        self.clearFocus()
        super(MyButt, self).leaveEvent(event)

    def keyPressEvent(self, event: qt.QKeyEvent) -> None:
        """
        Listen for key press events to set the button's value.

        :param event: The key press event.
        """
        if self.hasFocus():
            if event.key() in (qt.Qt.Key_0, qt.Qt.Key_X):
                self.setValue(0)
            elif event.key() == qt.Qt.Key_1:
                self.setValue(1)
            elif event.key() == qt.Qt.Key_2:
                self.setValue(2)
        super(MyButt, self).keyPressEvent(event)

    def wheelEvent(self, event: qt.QWheelEvent) -> None:
        """
        Cycle through values using the scroll wheel, stops at 0 and 2.

        :param event: The wheel event.
        """
        delta: int = event.angleDelta().y()

        # Scroll up (decrement value) if possible
        if delta > 0 and self.value > 0:
            self.value -= 1

        # Scroll down (increment value) if possible
        elif delta < 0 and self.value < 2:
            self.value += 1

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

        # Set column widths based on the Config
        self.table.setColumnWidth(0, Config.assetNameWidth)
        self.table.setColumnWidth(1, Config.frustumCheckWidth)
        for i in range(2, 5):
            self.table.setColumnWidth(i, Config.batchButtonWidth)
        for i in range(5, total_columns):
            self.table.setColumnWidth(i, Config.shotButtonWidth)

        # Set header labels for the table
        headers = ['Asset', 'Frustr Chk', 'Batch', '', '', ''] + [
            shot.split('_')[-1] for shot in shotnames
        ]
        self.table.setHorizontalHeaderLabels(headers)

        # Apply background colors to header and alternating rows
        self._applyColors(total_columns)

        # Adjust header alignment and set column resize modes
        header: qt.QHeaderView = self.table.horizontalHeader()
        for i in range(total_columns):
            header.setSectionResizeMode(i, QHeaderView.Fixed)
            item: qt.QTableWidgetItem = self.table.horizontalHeaderItem(i)
            if item:
                item.setTextAlignment(Qt.AlignCenter)

    def populate(self, qshot_format):
        """
        Populate the table with qshot data.
        """
        self.clear()  # Clear the table

        # Collect all shot names
        shotnames = []
        for assetdata in qshot_format.values():
            shotnames.extend(assetdata['cloth']['shots'].keys())
        shotnames = sorted(set(shotnames))

        # Recalculate total columns and rows
        total_columns = 1 + 1 + 3 + len(shotnames) + _SPACER_COLUMN
        total_rows = 1
        for asset in qshot_format.values():
            total_rows += len(asset) * 2

        self.setRowCount(total_rows)
        self.setColumnCount(total_columns)

        # Update the header with new shotnames
        headers = ['Asset', 'Frustr Chk', 'Batch', '', '', ''] + list(shotnames)
        self.setHorizontalHeaderLabels(headers)

        # Populate table with asset data
        current_row = 0
        for assetName, assetData in qshot_format.items():
            # Add asset name row
            self._assetNameRow(current_row, assetName)
            current_row += 1

            for assetType, data in assetData.items():
                # Add asset type cell
                self._assetTypeCell(assetName, assetType, current_row, self._total_columns)

                # Add frustum check cell
                self._frustrumCheckCell(assetName, assetType, current_row, data)

                # Add batch buttons
                self._batchButtons(current_row)

                # Add shot buttons or 'N/A' labels
                for col, shot in enumerate(shotnames):
                    self._shotCell(shot, data, current_row, col, assetName, assetType)
                current_row += 1


    def _assetNameRow(self, current_row: int, assetName: str) -> None:
        """
        Populate the asset name row in the table.

        :param current_row: The row index to populate.
        :param assetName: The name of the asset.
        """
        assetItem = QTableWidgetItem(assetName)
        assetItem.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        font = QFont()
        font.setBold(True)
        assetItem.setFont(font)
        self.table.setItem(current_row, 0, assetItem)
        # Cells in this row can be merged if needed (currently commented out)

    def _assetTypeCell(self, assetName: str, assetType: str, current_row: int, total_columns: int) -> None:
        """
        Populate the asset type cell and clear other cells in the row.

        :param assetName: The name of the asset.
        :param assetType: The type of the asset (e.g., 'groom', 'cloth').
        :param current_row: The row index to populate.
        :param total_columns: Total number of columns in the table.
        """
        # Indent the asset type for visual hierarchy
        assetItem = QTableWidgetItem('       ' + assetType)
        assetItem.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.table.setItem(current_row, 0, assetItem)

        # Clear other cells in the row
        for i in range(1, total_columns):
            naItem = QTableWidgetItem('')
            self.table.setItem(current_row, i, naItem)

    def _frustrumCheckCell(self, assetName: str, assetType: str, current_row: int, data: Dict) -> None:
        """
        Add a checkbox for the frustum check in the specified cell.

        :param assetName: The name of the asset.
        :param assetType: The type of the asset.
        :param current_row: The row index to populate.
        :param data: The data dictionary for the asset type.
        """
        # Create and configure the frustum checkbox
        frustumCheck = QCheckBox()
        frustumCheck.setChecked(data['frustum'])
        frustumCheck.stateChanged.connect(
            lambda state, a=assetName, t=assetType: self.updateFrustum(a, t, state)
        )
        self.table.setCellWidget(current_row, 1, frustumCheck)

    def _batchButtons(self, current_row: int) -> None:
        """
        Add batch buttons ('X', '1', '2') to the specified row.

        :param current_row: The row index to populate.
        """
        for i, (label, value) in enumerate([('X', 0), ('1', 1), ('2', 2)]):
            btn = QPushButton(label)
            btn.setFixedWidth(Config.batchButtonWidth)
            # Connect button click to set all shot values in the row
            btn.clicked[bool].connect(
                lambda checked, v=value, r=current_row: self.setAllShotValues(v, r)
            )
            self.table.setCellWidget(current_row, 2 + i, btn)

    def _shotCell(self, shot: str, data: Dict, current_row: int, col: int, assetName: str, assetType: str) -> None:
        """
        Add a shot button or 'N/A' label to the specified cell.

        :param shot: The shot name.
        :param data: The data dictionary for the asset type.
        :param current_row: The row index to populate.
        :param col: The column index for the shot.
        :param assetName: The name of the asset.
        :param assetType: The type of the asset.
        """
        shotValue: Tuple[int, bool] = data['shots'].get(shot, None)
        OFFSET = 1
        color: QColor = Config.alternatingColors[(5 + OFFSET + col) % 2]

        if shotValue is not None:
            # Create a MyButt button for the shot
            btn = MyButt(self.table, initialValue=shotValue[0])
            btn.setFixedWidth(Config.shotButtonWidth)
            btn.setEnabled(shotValue[1])  # Disable button if not enabled
            # Connect button signal to update shot value
            btn.myButtChanged.connect(
                lambda value, a=assetName, t=assetType, s=shot: self.updateShotValue(a, t, s, value)
            )
            self.table.setCellWidget(current_row, 5 + OFFSET + col, btn)
        else:
            # If shot is not available, display an empty cell with background color
            naItem: qt.QTableWidgetItem = QTableWidgetItem('')
            naItem.setTextAlignment(Qt.AlignCenter)
            naItem.setBackground(color)
            self.table.setItem(current_row, 5 + OFFSET + col, naItem)

    # ..................................................................................

    def updateFrustum(self, assetName: str, assetType: str, state: int) -> None:
        """
        Update the frustum check state for a specific asset and type.

        :param assetName: The name of the asset.
        :param assetType: The type of the asset.
        :param state: The state of the checkbox.
        """
        assets[assetName][assetType]['frustum'] = bool(state)
        print(f"Updated frustum check for {assetName} {assetType} to {bool(state)}")

    def setAllShotValues(self, value: int, row: int) -> None:
        """
        Set all shot button values in the specified row.

        :param value: The value to set for all shots (0, 1, or 2).
        :param row: The row index where the shots are located.
        """
        # Loop over shot buttons in the given row and set their value
        for col in range(5, self.table.columnCount()):
            widget: QWidget = self.table.cellWidget(row, col)
            if isinstance(widget, MyButt):
                widget.setValue(value)

    def updateShotValue(self, assetName: str, assetType: str, shotName: str, value: int) -> None:
        """
        Update the value of a specific shot for an asset.

        :param assetName: The name of the asset.
        :param assetType: The type of the asset.
        :param shotName: The name of the shot.
        :param value: The new value for the shot.
        """
        # Update the shot value while preserving its enabled state
        current_enabled: bool = assets[assetName][assetType]['shots'][shotName][1]
        assets[assetName][assetType]['shots'][shotName] = (value, current_enabled)
        print(f"Updated {assetName} {assetType} shot {shotName} to {value}")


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

class CFXManager(QWidget):
    """
    The main widget for managing CFX assets and their configurations.
    Displays a table with assets, frustum checks, batch buttons, and shot buttons.
    """

    def __init__(self) -> None:
        """
        Initialize the CFXManager widget and set up the UI.
        """
        super().__init__()
        self.initUI()

    def initUI(self) -> None:
        """
        Set up the user interface, including the table and its properties.
        """
        # Calculate total number of columns: Asset name + Frustum + Batch buttons + Shots + Spacer
        total_columns: int = 1 + 1 + 3 + len(shotnames) + _SPACER_COLUMN

        # Calculate total number of rows: Header + asset rows
        total_rows = 1
        for asset in assets.values():
            total_rows += len(asset) * 2  # One row per asset type

        # Create the table widget with the calculated rows and columns
        self.table = HappyTable(total_rows, total_columns)

        # Populate the table with asset data
        self.table.populate(assets)

        # Set up the toolbar
        toolbar = qt.QToolBar()

        toolbar.addWidget(qt.QLabel('Sequence:'))
        # Create a QLineEdit
        self.line_edit = qt.QLineEdit()
        self.line_edit.setMaximumWidth(100)
        toolbar.addWidget(self.line_edit)
        toolbar.addWidget(qt.QLabel(' '))

        # Create a QPushButton called 'Go!'
        go_button = qt.QPushButton('Go!')
        toolbar.addWidget(go_button)

        # Connect the button's clicked signal to a method
        go_button.clicked.connect(self.on_go_clicked)

        # Set the layout with the toolbar and the table widget
        layout = qt.QVBoxLayout()
        layout.addWidget(toolbar)
        layout.addWidget(self.table)
        self.setLayout(layout)

        # Set window properties
        self.setWindowTitle('CFX Manager')
        self.resize(1000, 600)


    def on_go_clicked(self):
        """
        Handle the Go! button click event.
        """
        seq = self.line_edit.text()

        # Load qcache data
##        qcache_data = reader.read_qcache_assetlists('fullgass', seq)
        qcache_data = {
            'q005.0_s001.0': {'assets': ['ludvig', 'reodor', 'solan'], 'exists': True},
            'q005.0_s003.0': {'assets': ['ludvig', 'reodor', 'solan'], 'exists': True},
            'q005.0_s003.5': {'assets': ['ludvig', 'reodor', 'solan'], 'exists': True},
            'q005.0_s004.0': {'assets': ['ludvig', 'reodor', 'solan'], 'exists': True},
            'q005.0_s005.0': {'assets': ['ludvig', 'reodor', 'solan'], 'exists': True},
            'q005.0_s006.0': {'assets': ['ludvig', 'reodor', 'solan'], 'exists': True},
            'q005.0_s008.0': {'assets': ['ludvig', 'reodor', 'solan'], 'exists': True}
        }
        massaged = {}
##        shotnames = sorted(qcache_data.keys())  # Collect all shot names
        for shot, shot_data in qcache_data.items():
            massaged[shot] = {'assets': shot_data['assets']}

        qshot_format = ddata.qcache_to_qshot(massaged)

##        for shot, shotdata in qshot_format.items():
##            if shotdata['exists']:
##                massaged[shot] = {'assets': shotdata['assets']}
##                # Collect shot names under 'cloth' entries
##                for asset, data in shotdata['assets'].items():
##                    if 'cloth' in data:
##                        shotnames.update(data['cloth']['shots'].keys())


        # Prepare table for new data
        self.table.populate(qshot_format)



        # TODO:
        """
    In on_go_clicked, once weve loaded qcache_data, call self.table.populate with qshot_format data
    In populate, clear the table, then reset it with the data from qshot_data


    Do something similar to this:


    # Calculate total number of columns: Asset name + Frustum + Batch buttons + Shots + Spacer
    total_columns: int = 1 + 1 + 3 + len(shotnames) + _SPACER_COLUMN

    # Calculate total number of rows: Header + asset rows
    total_rows = 1
    for asset in assets.values():
        total_rows += len(asset) * 2  # One row per asset type

    You must extract shotnames by combining ALL shotnames found in qshot data
    which looks like this:. It\s sufficient to only read shotnames from cloth entries under each asset and then combine the whole thing into one list


    {'cogg': {'cloth': {'frustum': True, 'shots': {'s002': (1, True)}},
              'groom': {'frustum': True, 'shots': {'s002': (1, True)}}},
     'flaHouseArmChair': {'cloth': {'frustum': True, 'shots': {'s001': (1, True)}},
                          'groom': {'frustum': True, 'shots': {'s001': (1, True)}}},
     'flaHouseIntCup': {'cloth': {'frustum': True, 'shots': {'q002': (1, True)}},
                        'groom': {'frustum': True, 'shots': {'q002': (1, True)}}},
     'flaHouseIntGlobe': {'cloth': {'frustum': True, 'shots': {'q002': (1, True)}},
                          'groom': {'frustum': True, 'shots': {'q002': (1, True)}}},

        """


def poo(result_dict):
    # Your implementation here
    pass


if __name__ == "__main__":
    from qshot.apps.cfx_settings._demo import assets, shotnames

    app: QApplication = QApplication(sys.argv)
    from qshot.qt.style import applyStyle

    # Apply the custom style to the application
    applyStyle()

    # Initialize and display the CFXManager window
    window = CFXManager()
    window.show()

    from qshot.lib.qdebug.widgets import make_debug_hotkeys
    make_debug_hotkeys(window)

    # Execute the application's main loop
    sys.exit(app.exec_())
