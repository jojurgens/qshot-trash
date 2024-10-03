import sys
from qshot.qt.QtGui import QVBoxLayout, QLabel, QPainter, QWidget
from qshot.qt import QtGui, QtWidgets
from qshot.qt.QtGui import QPainter, QColor
from qshot.qt.QtGui import QHBoxLayout, QLabel, QWidget
from qshot.qt.QtCore import Qt
from qshot.qt import QtCore

if sys.version_info.major==3:
	from PySide2.QtCharts import QtCharts

class TaskPie(QWidget):
	def __init__(self, parent, data):
		super(TaskPie, self).__init__(parent)


		# Create a horizontal layout widget
		layout = QtWidgets.QHBoxLayout(self)

		# Pie chart setup
		chart = QtCharts.QChart()
		chart.setBackgroundBrush(QtGui.QBrush(QtGui.QColor("#333")))  # Dark background
		chart.setTitleBrush(QtGui.QBrush(QtGui.QColor("#fff")))  # White title text

		# Pie series setup
		series = QtCharts.QPieSeries()
		for label, value in data:
			series.append('%s: %s' % (label, value), value)
		series.setLabelsPosition(QtCharts.QPieSlice.LabelOutside)

		# Adding the pie series to the chart
		chart.addSeries(series)
		chart.setAnimationOptions(QtCharts.QChart.NoAnimation)
		chart.legend().setAlignment(Qt.AlignLeft)
		chart.legend().setLabelColor(QColor("#fff"))  # White label text
		chart.legend().setMinimumSize(QtCore.QSize(150, 30))

		# Chart view setup
		chart_view = QtCharts.QChartView(chart)
		chart_view.setRenderHint(QPainter.Antialiasing)
		chart_view.setMaximumSize(235, 100)
		chart_view.setFixedWidth(235)

		chart_view.setContentsMargins(0, 0, 0, 0)
		chart.layout().setContentsMargins(0, 0, 0, 0)
		chart.setMargins(QtCore.QMargins(0, 0, 0, 0))
		chart.setBackgroundRoundness(0)
		chart.setMargins(QtCore.QMargins(0, 0, 0, 0))


		sizePolicy = QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Minimum)
		chart_view.setSizePolicy(sizePolicy)
		self.setSizePolicy(sizePolicy)

		layout.addWidget(chart_view)
		self.setLayout(layout)