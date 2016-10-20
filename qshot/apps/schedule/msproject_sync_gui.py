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

import qshot
from qshot import __version__
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
import qshot.icons2 as qicons
import qshot.configg.gui as guiconfig
import qshot.qt.widgets.pathWidget2 as pathWidget2
from qshot.apps.history import TaskHistory
import msproject_sync
if qshot.QGRID1:
	from qshot.qgrid.controller import Controller
else:
	from qshot.qgrid2.controller import Controller

#TESTFILE = ['', (r"C:\Users\joju\Downloads\18.feb_Knutsen.csv")]['jxj' in __file__]

HISTORY_TAB = False

class ChangeList(QtGui.QMainWindow):
	def __init__(self, parent, standalone=True, lazy=False):
		super(ChangeList, self).__init__(parent)
		set_windows_app_id('MsProjectSync')

		self.DICT = self.__dict__
		self.setWindowTitle(u'ProjectSync %s' % __version__)
		self.setWindowIcon(qicons.launcher.gantt.getQIcon())
		self.resize(1200, 900)

		self.build()

		if standalone:
			import qshot.qt.darkscheme
			qshot.qt.darkscheme.applyScheme(self)

		self.show()

		if not lazy:
			self.setCursor(Qt.BusyCursor)
			self.load()
			self.setCursor(Qt.ArrowCursor)


	def build(self):
		self._guiStuff = {}
		self.centralwidget = widget = QtGui.QWidget(self)
		self._guiStuff['mainLayout'] = lay = QtGui.QVBoxLayout(widget)
		self.setCentralWidget(widget)

		self._add_grid()
		lay.addWidget(self.grid.gridView)

		self.filterBar = self._build_filterBar(widget)


		butt1 = QtGui.QPushButton(' Update Ms Project')
		self._guiStuff['button_qs_to_ms'] = butt1
		butt1.setFixedWidth(150)
		butt1.setMinimumHeight(35)
		butt1.setStyleSheet(guiconfig.blueButton)
		butt1.setIcon(qicons.logos.MicrosoftProject.QIcon)
		butt1.clicked.connect(lambda: self.save('qs_to_ms'))


		butt2 = QtGui.QPushButton(' Update Qshot')
		self._guiStuff['button_ms_to_qs'] = butt2
		butt2.setFixedWidth(150)
		butt2.setMinimumHeight(40)
		butt2.setStyleSheet(guiconfig.blueButton)
		butt2.setIcon(qicons.launcher.film_clapper_black.QIcon)
		butt2.clicked.connect(lambda: self.save('ms_to_qs'))

		self._guiStuff['buttonLayout'] = lay2 = QtGui.QHBoxLayout()
		lay2.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                               QtGui.QSizePolicy.Minimum))
		lay2.addWidget(butt1)
		lay2.addWidget(butt2)


##		font = QtGui.QFont()
##		font.setPointSize(12)
##		font.setWeight(50)
##		font.setBold(True)

		lay.addWidget(self.filterBar)

		if HISTORY_TAB:
			self.taskHistory = TaskHistory(self)
			self.taskHistory.setSizePolicy(QtGui.QSizePolicy.Expanding,
				                           QtGui.QSizePolicy.Expanding)

			mainArea = QtGui.QSplitter(QtCore.Qt.Horizontal)
			mainArea.addWidget(self.grid.gridView)

			tabsRight = QtGui.QTabWidget()
			tabsRight.hide()
			tabsRight.setTabPosition(QtGui.QTabWidget.East)

			tabHistoryScroll = QtGui.QScrollArea(self)
			tabHistoryScroll.setWidget(self.taskHistory)
			tabsRight.addTab(tabHistoryScroll, ' Task History ')

			self.orphans = QtGui.QPlainTextEdit()
			self.orphans.setStyleSheet("font: 9pt \"Courier\";");
			self.orphans.setReadOnly(True)

			tabsRight.addTab(self.orphans, ' Orphans ')

			mainArea.addWidget(tabsRight)

			self.grid.signal_afterSelectionChanged_DATA.connect(self.update_taskhistory)
			mainArea.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
			lay.addWidget(mainArea)
		else:
			lay.addWidget(self.grid.gridView)

		lay.addLayout(lay2)


	def update_taskhistory(self, view, rows):
		if not rows:
			self.taskHistory.grid.clear()
		else:
			task = rows[0]['sourcedata']['db_task']
			if task:
				self.taskHistory.load(task_id=task.id)
			else:
				self.taskHistory.grid.clear()


	def _build_filterBar(self, parent):

		def _add_checkbox(label, checked=True):
			cb = QtGui.QCheckBox(label+'  ')
			cb.clicked.connect(self.filterRows)
			cb.setChecked(checked)
			return cb

		groupBox = QtGui.QWidget(parent)
		#groupBox.setTitle('Filters')
		layout = QtGui.QHBoxLayout(groupBox)

		self.whatCombo = QtGui.QComboBox(groupBox)
		self.whatCombo.addItem('elias Asset')
		self.whatCombo.addItem('')
		self.whatCombo.addItem('knutsen Shot')
		self.whatCombo.addItem('knutsen Asset')
		self.whatCombo.addItem('aukrust_maaneferd Asset')
		self.whatCombo.addItem('aukrust_maaneferd Shot')
		layout.addWidget(QtGui.QLabel('What: '))
		layout.addWidget(self.whatCombo)
		self.whatCombo.currentIndexChanged.connect(self.load)

		self.directionCombo = QtGui.QComboBox(groupBox)
		self.directionCombo.addItem('Project > Qshot')
		self.directionCombo.addItem('Qshot > Project')
		layout.addWidget(QtGui.QLabel('Direction: '))
		layout.addWidget(self.directionCombo)

		self.show_start_date = _add_checkbox('Start', False)
		self.show_due_date   = _add_checkbox('End', False)
		self.show_duration   = _add_checkbox('Duration')
		self.show_status     = _add_checkbox('Status')
		self.show_user       = _add_checkbox('User')
		self.show_all        = QtGui.QPushButton('Show All')
		self.show_status.setDisabled(True)

		layout.addWidget(QtGui.QLabel('    Show: '))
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
		self.b_search.clicked.connect(self.filterRows)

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
		column_widths = {' ': 0,
		                 'comment': 155,
		                 'ms_key': 101,
		                 'ms_task_name': 163,
		                 'ms_value': 142,
		                 'qs_key': 63,
		                 'qs_value': 126,
		                 'qshot_task_name': 163,
		                 'step': 50}

		for code, name, typ, width in [
	        ##('attribute',       '', 'str', True),
	        ##('direction',       '', 'str', False),
	        ('ms_task_name',    '', 'str', False),
	        ('qshot_task_name', '', 'str', False),
	        ('step',            '', 'str', False),
	        ('ms_key',          '', 'str', False),
	        ('qs_key',          '', 'str', True),
	        ('qs_value',        '', 'str', True),
	        ('ms_value',        '', 'str', True),
	        ('comment',         '', 'str', True)
	        ]:
			if not name:
				name = '' + ' '.join([x.capitalize() for x in code.split('_')])
			columns.append({
		        'code': code,
		        'nicename': name,
		        'name': name,
		        'datatype': typ,
		        'hidden': code == 'attribute',
		        'width': column_widths.get(code, 50)
		    })

		self.grid = Controller(None,
	                      lazy = False,
	                      name = 'qshot_eventlog',
	                      app_id = ['qshot', 'eventlog'],
	                      columnConfig = columns)

	def load(self, *x):
		what = self.whatCombo.currentText()
		if not what:
			self.grid.clear()
			return

		project, entity_type = what.split(' ')
		direction = self.directionCombo.currentText()

		#if direction == 'Project > Qshot':
		reload(msproject_sync)
		self.tasklist = msproject_sync.MsToQshot(entity_type, project, lazy=True)
		#else:
		#	reload(msproject_sync)
		#	self.tasklist = msproject_sync.QshotToMs(entity_type, project, lazy=True)

		try:
			self.tasklist.connect()
		except AttributeError:
			QtGui.QMessageBox.critical(self, 'Error',
		                    ('Could not connect to Microsoft Project. '
		                     'It may not be running, no project is loaded '
		                     'in it,  or a dialog box is open in it. '
		                     'Please fix, then restart this window'),
		                    QtGui.QMessageBox.Ok)
			return
		except Exception as err:
			QtGui.QMessageBox.critical(self, 'Error',
		                    ('Something didn\'t work when trying to connect to MsProject:\n%s - %s' % (err.__class__.__name__,err)),
		                    QtGui.QMessageBox.Ok)
			return

		#if 'qshot-dev' in __file__:
		self.tasklist.main()
		self.tasklist.diff()

		data = []
		for change in self.tasklist.changes:
			row = change.copy()
			#if direction=='qshot>omni' and not row['
			#	continue
			data.append(row)
##			if row['qs_key']=='users' and not isinstance(row['new_value'], basestring):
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
			message = QtGui.QMessageBox.information(self.centralwidget, 'Nope, sorry',
			                              ("No changes found..."
			                               "\nor the correct document isn't open in MsProject..."
			                               "\nor something else."),
			                              QtGui.QMessageBox.Ok)
			#message.button(QtGui.QMessageBox.Ok).setButtonText('Whatever')
			return

		self.data = data
		#self.grid.updateView(data)
		self.filterRows()

##		if self.tasklist.orphan_records_by_step:
##			text = []
##			for step, tasks in self.tasklist.orphan_records_by_step.items():
##				text.append('\nFound %i qShot %s tasks with no match in csv:' % (len(tasks), step))
##				for t in tasks:
##					text.append('\t{code:<30}{usernames:<12}{status}'.format(**t.extract()))
##			self.orphans.setPlainText('\n'.join(text))
##		else:
##			self.orphans.setPlainText('')

	def filterRows(self, *x):
		show_start_date = self.show_start_date.isChecked()
		show_due_date = self.show_due_date.isChecked()
		show_duration = self.show_duration.isChecked()
		show_status = self.show_status.isChecked()
		show_user = self.show_user.isChecked()
		text = self.f_text.text()
		if text:
			from qshot.api.scratch import expand_shotname
			text = expand_shotname(text.replace('*','%'))
			text = text.replace('%','*')

		data = self.data[:]
		filtered = []
		for row in self.data:
			if text:
				if not any([fnmatch.fnmatch(str(row[x]), '*'+text.lower()+'*') \
					        for x in ('qshot_task_name','old_value','new_value')]):
					continue
			if row['qs_key']=='start_date' and show_start_date:
				filtered.append(row)
			elif row['qs_key']=='due_date' and show_due_date:
				filtered.append(row)
			elif row['qs_key']=='status' and show_status:
				filtered.append(row)
			elif row['qs_key']=='users' and show_user:
				filtered.append(row)
			elif row['qs_key']=='duration' and show_duration:
				filtered.append(row)

		self.grid.updateView(filtered)


	def keyPressEvent(self, event):
		keyPress = QtCore.QEvent.KeyPress
		if event.type() == keyPress and event.key() in (Qt.Key_Enter, Qt.Key_Return):
			self.filterRows()
		super(ChangeList, self).keyPressEvent(event)

	def save(self, direction):
		if direction == 'qs_to_ms':
			message = ('This will update the currently open Microsoft Project '
			           'file with values from Qshot. Are you sure you want to continue?')
		else:
			message = ('This will update Qshot with values from the currently open '
			           'Microsoft Project. Changes can NOT be undone. Are you sure you want to continue?')

		#if self.directionCombo.currentText()=='Project > Qshot':
		reply = QtGui.QMessageBox.question(self, 'You sure about this?', message,
	                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
	                        QtGui.QMessageBox.Yes)
		if reply==QtGui.QMessageBox.No:
			return

		tm = time.time()
		result = self.tasklist.save(direction)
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

	gui = ChangeList(parent, standalone)

	if standalone:
		qapp.exec_()
	else:
		return gui


if __name__=='__main__':
	main()