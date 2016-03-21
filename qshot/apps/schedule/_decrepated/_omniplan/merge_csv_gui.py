# -*- coding: utf-8-*-
import time, os, sys

# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot.config as CONFIG
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.widgets.pathWidget2 as pathWidget2
from qshot.qgrid.controller import Controller
from qshot.gui.misc import TaskHistory
import qshot.schedule.merge_csv as merge_csv

TESTFILE = ['', (r"C:\Users\joju\Downloads\18.feb_Knutsen.csv")]['jj' in __file__]

class ChangeList(QtGui.QMainWindow):
	def __init__(self, parent=None):
		super(ChangeList, self).__init__(parent)
		self.DICT = self.__dict__
		self.setWindowTitle(u'OmniDump 1.1 - © Vandelay Industries 1963')
		self.setWindowIcon(qicons.get_qvisten_icon().getQIcon())

		self.centralwidget = widget = QtGui.QWidget(self)
		lay = QtGui.QVBoxLayout(widget)
		self.setCentralWidget(widget)

		self._add_grid()
		lay.addWidget(self.grid.gridView)

		self.filterBar = self._build_filterBar(widget)
		self.loadBar = self._build_loadBar(widget)

		from qshot.qt.widgets import separator
		sep = separator.Separator(widget, True)

		lay.addWidget(self.loadBar)
		lay.addWidget(sep)
		lay.addWidget(self.filterBar)

		self.taskHistory = TaskHistory()

		mainArea = QtGui.QSplitter(QtCore.Qt.Horizontal)
		mainArea.addWidget(self.grid.gridView)

		tabsRight = QtGui.QTabWidget()
		tabsRight.addTab(self.taskHistory, 'Task History')
		self.orphans = QtGui.QPlainTextEdit()
		self.orphans.setStyleSheet("font: 9pt \"Courier\";");
		self.orphans.setReadOnly(True)

		tabsRight.addTab(self.orphans, 'Orphans')

		mainArea.addWidget(tabsRight)
		mainArea.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)

		self.grid.signal_afterSelectionChanged_DATA.connect(self.update_taskhistory)

		lay.addWidget(mainArea)
		lay.addWidget(self.go_button)

	def update_taskhistory(self, view, rows):
		if not rows:
			self.taskHistory.grid.clear()
		else:
			task = rows[0]['sourcedata']['qshot_task']
			if task:
				self.taskHistory.load(task_id=task.id)
			else:
				self.taskHistory.grid.clear()

	def _build_loadBar(self, parent):
		groupBox = QtGui.QWidget(parent)
		#groupBox.setTitle('Load Csv')
		layout = QtGui.QHBoxLayout(groupBox)

		self.directionCombo = QtGui.QComboBox(groupBox)
		self.directionCombo.addItem('omni>qshot')
		self.directionCombo.addItem('qshot>omni')


		self.pathWidget2 = pathWidget2.PathWidget(groupBox,
		                                          fileMode='ExistingFile')
		if CONFIG.IS_DEV:
			self.pathWidget2.setText(TESTFILE)

		#self.entity_type = QtGui.QComboBox()
		#self.entity_type.ad
		self.asset = QtGui.QRadioButton('Asset')
		self.shot  = QtGui.QRadioButton('Shot')
		self.buttonGroup1 = QtGui.QButtonGroup(groupBox)
		self.buttonGroup1.addButton(self.asset)
		self.buttonGroup1.addButton(self.shot)

		self.knutsen = QtGui.QRadioButton('Knutsen')
		self.rulletrappen  = QtGui.QRadioButton('Rulletrappen')
		self.buttonGroup2 = QtGui.QButtonGroup(groupBox)
		self.buttonGroup2.addButton(self.asset)
		self.buttonGroup2.addButton(self.shot)

		self.go_button = QtGui.QPushButton('Go baby go')
		self.go_button.setMinimumHeight(30)
		self.go_button.setStyleSheet('color: yellow')
		self.go_button.clicked.connect(self.save)

		self.parseButton = QtGui.QPushButton('Read CSV')
		self.parseButton.clicked.connect(self.parse_csv)

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setWeight(50)
		font.setBold(True)
		self.go_button.setFont(font)

		layout.addWidget(QtGui.QLabel('Direction: '))
		layout.addWidget(self.directionCombo)

		layout.addWidget(QtGui.QLabel('    CSV file: '))
		layout.addWidget(self.pathWidget2)

		layout.addWidget(QtGui.QLabel('   Entity Type: '))
		layout.addWidget(self.asset)
		layout.addWidget(self.shot)

		layout.addWidget(QtGui.QLabel('   Project: '))
		layout.addWidget(self.knutsen)
		layout.addWidget(self.rulletrappen)

		layout.addWidget(QtGui.QLabel('   '))
		layout.addWidget(self.parseButton)
		return groupBox

	def _build_filterBar(self, parent):

		def _add_checkbox(label):
			cb = QtGui.QCheckBox(label+'  ')
			cb.clicked.connect(self.refresh)
			cb.setChecked(True)
			return cb

		groupBox = QtGui.QWidget(parent)
		#groupBox.setTitle('Filters')
		layout = QtGui.QHBoxLayout(groupBox)

		self.show_start_date = _add_checkbox('Start')
		self.show_due_date   = _add_checkbox('End')
		self.show_duration   = _add_checkbox('Duration')
		self.show_status     = _add_checkbox('Status')
		self.show_user       = _add_checkbox('User')
		self.show_all        = QtGui.QPushButton('Show All')
		self.show_status.setDisabled(True)

		layout.addWidget(QtGui.QLabel(' Show: '))
		layout.addWidget(self.show_start_date)
		layout.addWidget(self.show_due_date)
		layout.addWidget(self.show_duration)
		layout.addWidget(self.show_status)
		layout.addWidget(self.show_user)
		layout.addWidget(self.show_all)

		self.show_status.hide()
		self.show_all.hide()

		self.f_text = QtGui.QLineEdit()
		self.b_search = QtGui.QPushButton('Search')
		self.b_search.setToolTip('Search task name/values')
		self.b_search.clicked.connect(self.refresh)

		layout.addWidget(self.f_text)
		layout.addWidget(self.b_search)

		import database_config
		if database_config.mysql_test_database:
			label = QtGui.QLabel('  Using test database')
			label.setStyleSheet('color: orange')
			layout.addWidget(label)
		return groupBox

	def _add_grid(self):
			columns = []
			column_widths = {'code': 202,
			                 'direction': 93,
			                 'old_value': 110,
			                 'new_value': 110,
			                 'omni_key': 84,
			                 'qshot_key': 100,
			                 'task_name': 163}

			for code, typ, width in [
				('code',      'str', True),
				('direction', 'str', False),
				('task_name', 'str', False),
				('omni_key',  'str', False),
				('qshot_key', 'str', True),
				('old_value', 'str', True),
				('new_value', 'str', True),
				('comment', 'str', True)
				]:
				name = ' '.join([x.capitalize() for x in code.split('_')])
				columns.append({
					'code': code,
					'nicename': name,
					'name': name,
					'datatype': typ,
					'hidden': code == 'code',
					'width': column_widths.get(code, 50)
				})

			self.grid = Controller(None,
			                  lazy = False,
			                  name = 'qshot_eventlog',
			                  app_id = ['qshot', 'eventlog'],
			                  columnConfig = columns)

	def parse_csv(self):
		direction = self.directionCombo.currentText()
		entity_type = ['Asset', 'Shot'][self.shot.isChecked()]
		project     = ['Knutsen', 'Rulletrappen'][self.rulletrappen.isChecked()]
		csv_path = self.pathWidget2.text()

		if not csv_path:
			QtGui.QMessageBox.critical(self.centralwidget, 'Oh come oooon',
			                           'Please select a CSV file', QtGui.QMessageBox.Ok)
			return
		if not entity_type:
			QtGui.QMessageBox.critical(self.centralwidget, 'You silly little man',
			                           'Please select entity type', QtGui.QMessageBox.Ok)
			return
		if not project:
			QtGui.QMessageBox.critical(self.centralwidget, 'Oh for crying out loud',
			                           'Please select entity type')
			return

		reload(merge_csv)
		if direction == 'qshot>omni':
			self.omni = merge_csv.QshotToOmni(entity_type, project,
			                               self.pathWidget2.text())
		else:
			self.omni = merge_csv.OmniToQshot(entity_type, project,
			                                  self.pathWidget2.text())

		data = []
		for change in self.omni.CHANGES:
			row = change.copy()
			#if direction=='qshot>omni' and not row['
			#	continue
			data.append(row)
##			if row['qshot_key']=='users' and not isinstance(row['new_value'], basestring):
##				if row['old_value']:
##					row['old_value'] = row['old_value'][0]['name']
##				else:
##					row['old_value'] = ''
##				if row['new_value']:
##					row['new_value'] = row['new_value'][0]['name']
##				else:
##					row['new_value'] = ''

		if not data:
			self.grid.clear()
			QtGui.QMessageBox.information(self.centralwidget, 'Nope, sorry',
			                              ("No changes found - or you haven't selected all the shit \n"
			                               "you're supposed to in the gui. Dude."),
			                              QtGui.QMessageBox.Ok)
			return
		self.load(data)

	def load(self, data):
		self.data = data
		self.grid.updateView(data)

		if self.omni.orphan_records_by_step:
			text = []
			for step, tasks in self.omni.orphan_records_by_step.items():
				text.append('\nFound %i Qshot %s tasks with no match in csv:' % (len(tasks), step))
				for t in tasks:
					text.append('\t{code:<30}{usernames:<12}{status}'.format(**t.extract()))
			self.orphans.setPlainText('\n'.join(text))
		else:
			self.orphans.setPlainText('')

	def refresh(self, *x): # todo: clashes w contextmenu reload
		import qshot.schedule.scratch as scratch
		reload(scratch)
		scratch.refresh(self)

	def keyPressEvent(self, event):
		keyPress = QtCore.QEvent.KeyPress
		if event.type() == keyPress and event.key() in (Qt.Key_Enter, Qt.Key_Return):
			self.refresh()
		super(ChangeList, self).keyPressEvent(event)

	def save(self, *x):
		if self.directionCombo.currentText()=='omni>qshot':
			reply = QtGui.QMessageBox.question(self,
		                        'You sure about this',
		                        ('This will overwrite data in the Qshot database.\n'
			                    'Are you absolutely sure that this is what you want to do?'),
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.No:
				return

		tm = time.time()
		result = self.omni.save()
		tm = time.time()-tm

		#message = 'Updated %i tasks in %i seconds' % (len(result), tm)

		QtGui.QMessageBox.information(self, "Happy Monkey",  result,
		                              QtGui.QMessageBox.Ok)

	def show(self):
		super(ChangeList, self).show()
		self.raise_()


def main(parent=None, standalone=True):

	if standalone:
		qapp = QtGui.QApplication([])
		qapp.dark = True

	#omni = OmniDump()

	gui = ChangeList(parent)
	#gui.go_button.clicked.connect(omni.save)

	if standalone:
		import qshot.qt.darkscheme
		qshot.qt.darkscheme.applyScheme(gui)

	gui.resize(1200, 900)
	gui.show()

	if standalone:
		qapp.exec_()
	else:
		return gui


if __name__=='__main__':
	main()