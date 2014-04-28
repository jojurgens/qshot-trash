import sys
from qshot.qt import QtCore, QtGui

class DarkPalette(object):
	'''Dark color scheme that (more or less) matches Maya's palette.

	http://groups.google.com/group/python_inside_maya/browse_thread/thread/8df2fa1da1290ab1?pli=1

	This looks best with the Plastique style.

	The palette doesn't work for all elements yet - for example, TreeView
	toolTips are too dark, and TreeView scroll bars look like crap.

	To preview the palette in Qt Designer, set the palette on QMainWindow to RGB
	68 68 68 (using the 'quick' option).
	'''

	groups = ['Disabled', 'Active', 'Inactive', 'Normal']

	roles = ['Window',
	         'Background',
	         'WindowText',
	         'Foreground',
	         'Base',
	         'AlternateBase',
	         #'ToolTipBase',
	         'ToolTipText',
	         'Text',
	        #'NoRole',
	         'Button',
	         'ButtonText',
	         'BrightText']

	colors = {'AlternateBase:Active': 4281216558L,
	          'AlternateBase:Disabled': 4281216558L,
	          'AlternateBase:Inactive': 4281216558L,
	          'AlternateBase:Normal': 4281216558L,
	          'Background:Active': 4282664004L,
	          'Background:Disabled': 4282664004L,
	          'Background:Inactive': 4282664004L,
	          'Background:Normal': 4282664004L,
	          'Base:Active': 4280953386L,
	          'Base:Disabled': 4280953386L,
	          'Base:Inactive': 4280953386L,
	          'Base:Normal': 4280953386L,
	          'BrightText:Active': 4280624421L,
	          'BrightText:Disabled': 4294967295L,
	          'BrightText:Inactive': 4280624421L,
	          'BrightText:Normal': 4280624421L,
	          'Button:Active': 4284769380L,
	          'Button:Disabled': 4283453520L,
	          'Button:Inactive': 4284769380L,
	          'Button:Normal': 4284769380L,
	          'ButtonText:Active': 4291348680L,
	          'ButtonText:Disabled': 4286611584L,
	          'ButtonText:Inactive': 4291348680L,
	          'ButtonText:Normal': 4291348680L,
	          'Foreground:Active': 4291348680L,
	          'Foreground:Disabled': 4286611584L,
	          'Foreground:Inactive': 4291348680L,
	          'Foreground:Normal': 4291348680L,
	          'NoRole:Active': 4291348680L,
	          'NoRole:Normal': 4278190080L,
	          'Text:Active': 4291348680L,
	          'Text:Disabled': 4285098345L,
	          'Text:Inactive': 4291348680L,
	          'Text:Normal': 4291348680L,
##	          'ToolTipBase:Active': 4278190080L,
##	          'ToolTipBase:Disabled': 4278190080L,
##	          'ToolTipBase:Inactive': 4278190080L,
##	          'ToolTipBase:Normal': 4278190080L,
	          'ToolTipText:Active': 4278190080L,
	          'ToolTipText:Disabled': 4278190080L,
	          'ToolTipText:Inactive': 4278190080L,
	          'ToolTipText:Normal': 4278190080L,
	          'Window:Active': 4282664004L,
	          'Window:Disabled': 4282664004L,
	          'Window:Inactive': 4282664004L,
	          'Window:Normal': 4282664004L,
	          'WindowText:Active': 4291348680L,
	          'WindowText:Disabled': 4286611584L,
	          'WindowText:Inactive': 4291348680L,
	          'WindowText:Normal': 4291348680L}

	def apply(self, app):
		'''Apply the palette to a app'''
		if 'maya' in sys.executable:
			return
		palette = QtGui.QPalette()
		for role in self.roles:
			for group in self.groups:

				color = QtGui.QColor(self.colors.get('%s:%s' % (role, group)))
				if not color:
					continue
				qGrp = getattr(QtGui.QPalette, group)
				qRl = getattr(QtGui.QPalette, role)
				palette.setColor(qGrp, qRl, color)
		QtGui.QApplication.setPalette(palette)
		return self


	def getPalette(self):
		'''Get an existing application's palette.'''
		palette = QtGui.QApplication.palette()
		#build a dict with all the colors
		result = {}
		for role in self.roles:
			for group in self.groups:
				qGrp = getattr(QtGui.QPalette, group)
				qRl = getattr(QtGui.QPalette, role)
				result['%s:%s' % (role, group)] =  palette.color(qGrp,qRl).rgba()
		return result

	def applyWindowPalette(self, MainWindow):
		if 'maya' in sys.executable:
			return
		palette = QtGui.QPalette()
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.WindowText, brush)
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Button, brush)
		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)
		brush = QtGui.QBrush(QtGui.QColor(85, 85, 85))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Midlight, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Dark, brush)
		brush = QtGui.QBrush(QtGui.QColor(45, 45, 45))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Mid, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Text, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.BrightText, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ButtonText, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Shadow, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.AlternateBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.ToolTipText, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)

		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.WindowText, brush)
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Button, brush)
		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)
		brush = QtGui.QBrush(QtGui.QColor(85, 85, 85))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Midlight, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Dark, brush)
		brush = QtGui.QBrush(QtGui.QColor(45, 45, 45))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Mid, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Text, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.BrightText, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ButtonText, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Shadow, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.AlternateBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))

		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.ToolTipText, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.WindowText, brush)
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Button, brush)
		brush = QtGui.QBrush(QtGui.QColor(102, 102, 102))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)
		brush = QtGui.QBrush(QtGui.QColor(85, 85, 85))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Midlight, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Dark, brush)
		brush = QtGui.QBrush(QtGui.QColor(45, 45, 45))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Mid, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Text, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.BrightText, brush)
		brush = QtGui.QBrush(QtGui.QColor(34, 34, 34))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ButtonText, brush)
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Shadow, brush)
		brush = QtGui.QBrush(QtGui.QColor(68, 68, 68))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.AlternateBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(255, 255, 220))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipBase, brush)
		brush = QtGui.QBrush(QtGui.QColor(0, 0, 0))
		brush.setStyle(QtCore.Qt.SolidPattern)
		palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.ToolTipText, brush)
		MainWindow.setPalette(palette)

		return self

if __name__ == "__main__":
	from demo_gui import Ui_Form
	app = QtGui.QApplication([])
	app.setStyle('Plastique')
	DarkPalette().apply(app)

	Form = QtGui.QWidget()
	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())