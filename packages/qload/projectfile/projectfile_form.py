from __future__ import print_function

import os, sys, time, datetime
from qshot.qt import QtGui,Qt
from qshot.qsix import basestring
from qshot.qsix import long
if not any(['spyderlib' in f for f in sys.path]):
	sys.path.append(r'E:\PYTHON\spyder')
os.environ['QT_API'] = 'pyqt'
TM = time.time()
import qshot.qt.spyder.formlayout as formlayout
print('spyderlib import: %s sec' % round(time.time()-TM, 3))

class FormDialog(formlayout.FormDialog):
	"""Form Dialog"""
	def __init__(self, data, title="", comment="",
		         icon=None, parent=None, apply=None):
		QtGui.QDialog.__init__(self, parent)

		self.apply_callback = apply

		# joju scrollArea fix
		self.scrollArea = QtGui.QScrollArea(self)
		self.scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
		self.scrollArea.setWidgetResizable(True)

		# Form
		if isinstance(data[0][0], (list, tuple)):
			self.formwidget = formlayout.FormTabWidget(data, comment=comment,
			                                           parent=self)
		elif len(data[0])==3:
			self.formwidget = formlayout.FormComboWidget(data, comment=comment,
			                                             parent=self)
		else:
			self.formwidget = formlayout.FormWidget(data, comment=comment,
			                                        parent=self)
		layout = QtGui.QVBoxLayout()

		self.float_fields = []
		self.formwidget.setup()
		##self.formwidget.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Expanding)

		# Button box
		self.bbox = bbox = QtGui.QDialogButtonBox(QtGui.QDialogButtonBox.Ok
		                                          |QtGui.QDialogButtonBox.Cancel)
		##self.formwidget.update_buttons.connect(self.update_buttons)
		if self.apply_callback is not None:
			apply_btn = bbox.addButton(QtGui.QDialogButtonBox.Apply)
			apply_btn.clicked.connect(self.apply) # PySide OK
		bbox.accepted.connect(self.accept)
		bbox.rejected.connect(self.reject)

		self.setLayout(layout)
		layout.addWidget(self.scrollArea)
		self.scrollArea.setWidget(self.formwidget)
		layout.addWidget(bbox)

		self.setWindowTitle(title)
		if not isinstance(icon, QtGui.QIcon):
			icon = QtGui.QWidget().style().standardIcon(QtGui.QStyle.SP_MessageBoxQuestion)
		self.setWindowIcon(icon)

def create_form(parent, row):
	data = []
	for k in sorted(row.keys()):
		if k in ('thumbnail _thumbnail _thumbnail2 context_data dev pub').split(' '):
			continue
		value = row[k]
		if not isinstance(value, (basestring, int, float, long)):
			value = str(value)
		if isinstance(value, long):
			value = int(value)
		data.append((k, value))

	def apply_test(data):
		print(data)
	form = FormDialog(data, title="Entity Data Test",
	                  comment = "Test - saving does not work.",
	                  apply = apply_test,
	                  parent = parent)
	form.resize(666, 800)
	form.show()
	return form

if __name__ == "__main__":
	def create_datalist_example():
##		return [('str', 'this is a string'),
##				('str', """this is a
##                MULTILINE
##                string"""),
##				('list', [0, '1', '3', '4']),
##				('list2', ['--', ('none', 'None'), ('--', 'Dashed'),
##				           ('-.', 'DashDot'), ('-', 'Solid'),
##				           ('steps', 'Steps'), (':', 'Dotted')]),
##				('float', 1.2),
##				(None, ''),
##				(None, '<b>Other:</b>'),
##				('int', 12),
##				('font', ('Arial', 10, False, True)),
##				('color', '#123409'),
##				('bool', True),
##				('date', datetime.date(2010, 10, 10)),
##				('datetime', datetime.datetime(2010, 10, 10)),
##				]
		return [('filename', ''),
				('full_path', ''),
				('step', ['--', ('', ''),
		                  ('-', 'Model'),
				          ('-.', 'Look'),
		                  ('-', 'Shapes'),
				          ('-', 'Rig'),]),
		        (None,''),
				('dev_created', datetime.date(1944,4,9)),
				('dev_modified', datetime.date(1944,4,9)),
				('dev_exists', -1),
				('dev_size_mb', -1.0),
		        (None,''),
				('pub_created', datetime.date(1944,4,9)),
				('pub_modified', datetime.date(1944,4,9)),
				('pub_exists', -1),
				('pub_size_mb', -1.0),
				]

	def create_datagroup_example():
		datalist = create_datalist_example()
		return ((datalist, "Category 1", "Category 1 comment"),
				(datalist, "Category 2", "Category 2 comment"),
				(datalist, "Category 3", "Category 3 comment"))

	#--------- datalist example
	datalist = create_datalist_example()
	def apply_test(data):
		print("data:", data)
	print("result:", formlayout.fedit(datalist, title="Example",
	                                  comment="This is just an <b>example</b>.",
	                                  apply=apply_test))

	#--------- datagroup example
	datagroup = create_datagroup_example()
	print("result:", formlayout.fedit(datagroup, "Global title"))

	#--------- datagroup inside a datagroup example
	datalist = create_datalist_example()
	datagroup = create_datagroup_example()
	print("result:", fedit(((datagroup, "Title 1", "Tab 1 comment"),
		                    (datalist, "Title 2", "Tab 2 comment"),
		                    (datalist, "Title 3", "Tab 3 comment")),
		                   "Global title"))
