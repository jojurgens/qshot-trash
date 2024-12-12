import os, sys

if __name__ == "__main__":
	# Add this version of Qshot to top of sys.path when running this file directly
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

	from qshot.qt.QtGui import QApplication
	from qshot.qt.widgets.accordion import *
	from qshot.qt.widgets.accordion import _demo as this
	app = QApplication(sys.argv)
	demo = this.hey_what_a_nice_demo_gui()
	demo.show()
	sys.exit(app.exec_())

from qshot.qt.QtGui import (
    QApplication, QVBoxLayout, QWidget, QScrollArea, QSlider, QLabel,
    QCheckBox, QFormLayout, QSpinBox, QGroupBox
)
from qshot.qt import Qt

from qshot.qt import QtCore
from qshot.qt.QtCore import Qt
from qshot.qt.QtGui import QVBoxLayout, QWidget, QLabel, QFormLayout, QSpinBox, QCheckBox, QScrollArea
from qshot.qsix import range2

from .accordion3 import *




def demoForm(parent):
	# type: (QWidget) -> QWidget
	"""Create and return a sample form widget with labels, edits, combo, spin and checkbox."""
	GroupBox = QWidget(parent)
	verticalLayout = QVBoxLayout(GroupBox)
	verticalLayout.setMargin(19)
	formLayout = QFormLayout()
	formLayout.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
	monkey1Label = QLabel(GroupBox)
	formLayout.setWidget(0, QFormLayout.LabelRole, monkey1Label)
	monkey1LineEdit = QLineEdit(GroupBox)
	formLayout.setWidget(0, QFormLayout.FieldRole, monkey1LineEdit)
	monnkey2Label = QLabel(GroupBox)
	formLayout.setWidget(1, QFormLayout.LabelRole, monnkey2Label)
	monkey3Label = QLabel(GroupBox)
	formLayout.setWidget(2, QFormLayout.LabelRole, monkey3Label)
	happyCheckBoxLabel = QLabel(GroupBox)
	formLayout.setWidget(3, QFormLayout.LabelRole, happyCheckBoxLabel)
	happyCheckBoxCheckBox = QCheckBox(GroupBox)
	formLayout.setWidget(3, QFormLayout.FieldRole, happyCheckBoxCheckBox)

	comboBox = QComboBox(GroupBox)
	[comboBox.addItem(str(i)) for i in range2(5)]
	formLayout.setWidget(1, QFormLayout.FieldRole, comboBox)
	spinBox = QSpinBox(GroupBox)
	formLayout.setWidget(2, QFormLayout.FieldRole, spinBox)
	verticalLayout.addLayout(formLayout)
	GroupBox.setWindowTitle("GroupBox")
	monkey1Label.setText("Text")
	monnkey2Label.setText("Combo")
	monkey3Label.setText("Spin")
	happyCheckBoxLabel.setText("CheckBox")
	comboBox.setItemText(0, "a")
	comboBox.setItemText(1, "b")
	comboBox.setItemText(2, "c")
	comboBox.setItemText(3, "d")
	return GroupBox


# --- Added Control Panel Widget ---
class ControlPanelWidget(QWidget):
	# type: (QWidget) -> None
	"""A control panel to adjust AccordionConfig settings interactively."""
	def __init__(self, accordion_widget, parent=None):
		super(ControlPanelWidget, self).__init__(parent)
		self.accordion_widget = accordion_widget
		self.initUI()

	def initUI(self):
		layout = QFormLayout()

		# HEADER_HEIGHT
		self.header_height_slider = QSlider(Qt.Horizontal)
		self.header_height_slider.setMinimum(10)
		self.header_height_slider.setMaximum(100)
		self.header_height_slider.setValue(AccordionConfig.HEADER_HEIGHT)
		self.header_height_slider.valueChanged.connect(self.update_header_height)
		layout.addRow("Header Height:", self.header_height_slider)

		# ITEM_CORNER_RADIUS
		self.corner_radius_slider = QSlider(Qt.Horizontal)
		self.corner_radius_slider.setMinimum(0)
		self.corner_radius_slider.setMaximum(20)
		self.corner_radius_slider.setValue(AccordionConfig.ITEM_CORNER_RADIUS)
		self.corner_radius_slider.valueChanged.connect(self.update_corner_radius)
		layout.addRow("Item Corner Radius:", self.corner_radius_slider)

		# DEFAULT_SPACING
		self.spacing_slider = QSlider(Qt.Horizontal)
		self.spacing_slider.setMinimum(0)
		self.spacing_slider.setMaximum(20)
		self.spacing_slider.setValue(AccordionConfig.DEFAULT_SPACING)
		self.spacing_slider.valueChanged.connect(self.update_spacing)
		layout.addRow("Default Spacing:", self.spacing_slider)

		# DEFAULT_MARGIN_L
		self.margin_l_slider = QSlider(Qt.Horizontal)
		self.margin_l_slider.setMinimum(0)
		self.margin_l_slider.setMaximum(20)
		self.margin_l_slider.setValue(AccordionConfig.DEFAULT_MARGIN_L)
		self.margin_l_slider.valueChanged.connect(self.update_margin_l)
		layout.addRow("Margin Left:", self.margin_l_slider)

		# DEFAULT_MARGIN_T
		self.margin_t_slider = QSlider(Qt.Horizontal)
		self.margin_t_slider.setMinimum(0)
		self.margin_t_slider.setMaximum(20)
		self.margin_t_slider.setValue(AccordionConfig.DEFAULT_MARGIN_T)
		self.margin_t_slider.valueChanged.connect(self.update_margin_t)
		layout.addRow("Margin Top:", self.margin_t_slider)

		# DEFAULT_MARGIN_R
		self.margin_r_slider = QSlider(Qt.Horizontal)
		self.margin_r_slider.setMinimum(0)
		self.margin_r_slider.setMaximum(20)
		self.margin_r_slider.setValue(AccordionConfig.DEFAULT_MARGIN_R)
		self.margin_r_slider.valueChanged.connect(self.update_margin_r)
		layout.addRow("Margin Right:", self.margin_r_slider)

		# DEFAULT_MARGIN_B
		self.margin_b_slider = QSlider(Qt.Horizontal)
		self.margin_b_slider.setMinimum(0)
		self.margin_b_slider.setMaximum(20)
		self.margin_b_slider.setValue(AccordionConfig.DEFAULT_MARGIN_B)
		self.margin_b_slider.valueChanged.connect(self.update_margin_b)
		layout.addRow("Margin Bottom:", self.margin_b_slider)

		# DEFAULT_GROUPBOX_MARGIN
		self.groupbox_margin_slider = QSlider(Qt.Horizontal)
		self.groupbox_margin_slider.setMinimum(0)
		self.groupbox_margin_slider.setMaximum(50)
		self.groupbox_margin_slider.setValue(AccordionConfig.DEFAULT_GROUPBOX_MARGIN)
		self.groupbox_margin_slider.valueChanged.connect(self.update_groupbox_margin)
		layout.addRow("GroupBox Margin:", self.groupbox_margin_slider)

		# DEFAULT_GROUPBOX_TOP_MARGIN
		self.groupbox_top_margin_slider = QSlider(Qt.Horizontal)
		self.groupbox_top_margin_slider.setMinimum(0)
		self.groupbox_top_margin_slider.setMaximum(50)
		self.groupbox_top_margin_slider.setValue(AccordionConfig.DEFAULT_GROUPBOX_TOP_MARGIN)
		self.groupbox_top_margin_slider.valueChanged.connect(self.update_groupbox_top_margin)
		layout.addRow("GroupBox Top Margin:", self.groupbox_top_margin_slider)

		# DEFAULT_GROUPBOX_SIDE_MARGIN
		self.groupbox_side_margin_slider = QSlider(Qt.Horizontal)
		self.groupbox_side_margin_slider.setMinimum(0)
		self.groupbox_side_margin_slider.setMaximum(50)
		self.groupbox_side_margin_slider.setValue(AccordionConfig.DEFAULT_GROUPBOX_SIDE_MARGIN)
		self.groupbox_side_margin_slider.valueChanged.connect(self.update_groupbox_side_margin)
		layout.addRow("GroupBox Side Margin:", self.groupbox_side_margin_slider)

		# DEFAULT_GROUPBOX_BOTTOM_MARGIN
		self.groupbox_bottom_margin_slider = QSlider(Qt.Horizontal)
		self.groupbox_bottom_margin_slider.setMinimum(0)
		self.groupbox_bottom_margin_slider.setMaximum(50)
		self.groupbox_bottom_margin_slider.setValue(AccordionConfig.DEFAULT_GROUPBOX_BOTTOM_MARGIN)
		self.groupbox_bottom_margin_slider.valueChanged.connect(self.update_groupbox_bottom_margin)
		layout.addRow("GroupBox Bottom Margin:", self.groupbox_bottom_margin_slider)

		# ROLLOUT_STYLE
		self.rollout_style_combo = QComboBox()
		self.rollout_style_combo.addItem("Rounded", AccordionConfig.ROLLOUT_ROUNDED)
		self.rollout_style_combo.addItem("Boxed", AccordionConfig.ROLLOUT_BOXED)
		self.rollout_style_combo.setCurrentIndex(0 if AccordionConfig.ROLLOUT_ROUNDED == AccordionConfig.ROLLOUT_ROUNDED else 1)
		self.rollout_style_combo.currentIndexChanged.connect(self.update_rollout_style)
		layout.addRow("Rollout Style:", self.rollout_style_combo)

		# DRAGDROP_MODE
		self.dragdrop_mode_combo = QComboBox()
		self.dragdrop_mode_combo.addItem("None", AccordionConfig.DRAGDROP_MODE_NONE)
		self.dragdrop_mode_combo.addItem("Internal", AccordionConfig.DRAGDROP_MODE_INTERNAL)
		self.dragdrop_mode_combo.setCurrentIndex(0 if AccordionConfig.DRAGDROP_MODE_NONE == AccordionConfig.DRAGDROP_MODE_NONE else 1)
		self.dragdrop_mode_combo.currentIndexChanged.connect(self.update_dragdrop_mode)
		layout.addRow("DragDrop Mode:", self.dragdrop_mode_combo)

		# DROP_BEHAVIOR_SPLIT_THRESHOLD
		self.drop_threshold_slider = QSlider(Qt.Horizontal)
		self.drop_threshold_slider.setMinimum(0)
		self.drop_threshold_slider.setMaximum(100)
		self.drop_threshold_slider.setValue(int(AccordionConfig.DROP_BEHAVIOR_SPLIT_THRESHOLD * 100))
		self.drop_threshold_slider.valueChanged.connect(self.update_drop_threshold)
		layout.addRow("Drop Threshold (%):", self.drop_threshold_slider)

		# SHOW_UNDERLINE
		self.show_underline_checkbox = QCheckBox()
		self.show_underline_checkbox.setChecked(AccordionConfig.SHOW_UNDERLINE)
		self.show_underline_checkbox.stateChanged.connect(self.update_show_underline)
		layout.addRow("Show Underline:", self.show_underline_checkbox)

		# Add stretch to push everything up
		layout.addRow(QLabel("Adjust the settings below to modify the Accordion items."))

		self.setLayout(layout)

	def update_header_height(self, value):
		AccordionConfig.HEADER_HEIGHT = value
		QApplication.processEvents()

	def update_corner_radius(self, value):
		AccordionConfig.ITEM_CORNER_RADIUS = value
		QApplication.processEvents()

	def update_spacing(self, value):
		AccordionConfig.DEFAULT_SPACING = value
		self.accordion_widget.mainLayout.setSpacing(value)
		QApplication.processEvents()

	def update_margin_l(self, value):
		AccordionConfig.DEFAULT_MARGIN_L = value
		self.accordion_widget.mainLayout.setContentsMargins(
			value,
			AccordionConfig.DEFAULT_MARGIN_T,
			AccordionConfig.DEFAULT_MARGIN_R,
			AccordionConfig.DEFAULT_MARGIN_B,
		)
		QApplication.processEvents()

	def update_margin_t(self, value):
		AccordionConfig.DEFAULT_MARGIN_T = value
		self.accordion_widget.mainLayout.setContentsMargins(
			AccordionConfig.DEFAULT_MARGIN_L,
			value,
			AccordionConfig.DEFAULT_MARGIN_R,
			AccordionConfig.DEFAULT_MARGIN_B,
		)
		QApplication.processEvents()

	def update_margin_r(self, value):
		AccordionConfig.DEFAULT_MARGIN_R = value
		self.accordion_widget.mainLayout.setContentsMargins(
			AccordionConfig.DEFAULT_MARGIN_L,
			AccordionConfig.DEFAULT_MARGIN_T,
			value,
			AccordionConfig.DEFAULT_MARGIN_B,
		)
		QApplication.processEvents()

	def update_margin_b(self, value):
		AccordionConfig.DEFAULT_MARGIN_B = value
		self.accordion_widget.mainLayout.setContentsMargins(
			AccordionConfig.DEFAULT_MARGIN_L,
			AccordionConfig.DEFAULT_MARGIN_T,
			AccordionConfig.DEFAULT_MARGIN_R,
			value,
		)
		QApplication.processEvents()

	def update_groupbox_margin(self, value):
		AccordionConfig.DEFAULT_GROUPBOX_MARGIN = value
		for item in self.accordion_widget.findChildren(AccordionItem):
			item.layout().setContentsMargins(
				value,
				AccordionConfig.DEFAULT_GROUPBOX_TOP_MARGIN,
				AccordionConfig.DEFAULT_GROUPBOX_SIDE_MARGIN,
				AccordionConfig.DEFAULT_GROUPBOX_BOTTOM_MARGIN,
			)
		QApplication.processEvents()

	def update_groupbox_top_margin(self, value):
		AccordionConfig.DEFAULT_GROUPBOX_TOP_MARGIN = value
		for item in self.accordion_widget.findChildren(AccordionItem):
			item.layout().setContentsMargins(
				AccordionConfig.DEFAULT_GROUPBOX_MARGIN,
				value,
				AccordionConfig.DEFAULT_GROUPBOX_SIDE_MARGIN,
				AccordionConfig.DEFAULT_GROUPBOX_BOTTOM_MARGIN,
			)
		QApplication.processEvents()

	def update_groupbox_side_margin(self, value):
		AccordionConfig.DEFAULT_GROUPBOX_SIDE_MARGIN = value
		for item in self.accordion_widget.findChildren(AccordionItem):
			item.layout().setContentsMargins(
				AccordionConfig.DEFAULT_GROUPBOX_MARGIN,
				AccordionConfig.DEFAULT_GROUPBOX_TOP_MARGIN,
				value,
				AccordionConfig.DEFAULT_GROUPBOX_BOTTOM_MARGIN,
			)
		QApplication.processEvents()

	def update_groupbox_bottom_margin(self, value):
		AccordionConfig.DEFAULT_GROUPBOX_BOTTOM_MARGIN = value
		for item in self.accordion_widget.findChildren(AccordionItem):
			item.layout().setContentsMargins(
				AccordionConfig.DEFAULT_GROUPBOX_MARGIN,
				AccordionConfig.DEFAULT_GROUPBOX_TOP_MARGIN,
				AccordionConfig.DEFAULT_GROUPBOX_SIDE_MARGIN,
				value,
			)
		QApplication.processEvents()

	def update_rollout_style(self, index):
		style = self.rollout_style_combo.currentData()
		AccordionConfig.ROLLOUT_ROUNDED = style == AccordionConfig.ROLLOUT_ROUNDED
		AccordionConfig.ROLLOUT_BOXED = style == AccordionConfig.ROLLOUT_BOXED
		for item in self.accordion_widget.findChildren(AccordionItem):
			item.setRolloutStyle(style)
		QApplication.processEvents()

	def update_dragdrop_mode(self, index):
		mode = self.dragdrop_mode_combo.currentData()
		AccordionConfig.DRAGDROP_MODE_NONE = mode == AccordionConfig.DRAGDROP_MODE_NONE
		AccordionConfig.DRAGDROP_MODE_INTERNAL = mode == AccordionConfig.DRAGDROP_MODE_INTERNAL
		self.accordion_widget.setDragDropMode(mode)
		QApplication.processEvents()

	def update_drop_threshold(self, value):
		AccordionConfig.DROP_BEHAVIOR_SPLIT_THRESHOLD = value / 100.0
		QApplication.processEvents()

	def update_show_underline(self, state):
		AccordionConfig.SHOW_UNDERLINE = state == Qt.Checked
		QApplication.processEvents()


def hey_what_a_nice_demo_gui():
	# type: () -> None
	"""Run a test GUI to demonstrate AccordionWidget and AccordionItem usage."""
	from qshot.qt.QtGui import QApplication
	from qshot.qt.qtwidgets2 import _demo

	qapp = QApplication.instance() or QApplication([])
	qtstyle.applyStyle()
	dlg = AccordionWidget(None)

	# Existing demo items
	box1 = _demo(dlg)
	box2 = demoForm(dlg)
	box3 = demoForm(dlg)
	i1 = dlg.addItem('a', 'Item A', box1, collapsed=False)
	i1.setShowClearButton(True, repaint=True)
	i2 = dlg.addItem('b', 'Item B', box2, collapsed=True)
	i2.setShowClearButton(True, repaint=True)
	i3 = dlg.addItem('c', 'Item C', box3, collapsed=False)
	i3.setShowClearButton(True, repaint=True)

	# --- Adding Control Panel Item ---
	control_panel = ControlPanelWidget(dlg)
	i4 = dlg.addItem('d', 'Control Panel', control_panel, collapsed=False)
	i4.setShowClearButton(False, repaint=True)

	dlg.setDragDropMode(AccordionConfig.DRAGDROP_MODE_INTERNAL)
	dlg.show()
	qapp.exec_()
