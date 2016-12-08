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
import qshot.lib.spyder.icon_manager as ima
import qshot.qt.widgets.checkBoxCombo2015 as checkBoxCombo2015
import qshot.configg.gui as guiconfig
import qshot.qt.qtwidgets as qtw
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
		self.setWindowIcon(qicons.launcher.gantt.getQIcon())

		self.DICT = self.__dict__
		self.setWindowTitle(u'ProjectSync %s' % __version__)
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
		butt2.setEnabled(False)

		self._guiStuff['buttonLayout'] = lay2 = QtGui.QHBoxLayout()
		lay2.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                               QtGui.QSizePolicy.Minimum))

		import qshot.lib.debug as debug
		wingButton = debug.build_wing_button(self)
		reloadButton = debug.build_reload_button(self)

		lay2.addWidget(wingButton)
		lay2.addWidget(reloadButton)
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
			cb.clicked.connect(self._loadFilteredRows)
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

		self.reloadButton = qtw.PushButton(self,
		                                   icon=ima.icon('reload'),
		                                   flat=True,
		                                   clicked=self.load,
		                                   fixedSize=None)
		layout.addWidget(self.reloadButton)

		layout.addWidget(QtGui.QLabel('    Show: '))
		checkBoxData = [{'code':x[1],
		                 'name': x[3],
		                 'checked': True,
		                 'shorttext': x[4]}
		                for x in msproject_sync.SYNC_COLUMNS]
		self._filterCombo_setData_afterShow = checkBoxData
		self.filterCombo = checkBoxCombo2015.setup(self, None)
		self.filterCombo.setMinimumWidth(220)
		#QtGui.QApplication.pr
		checkBoxData = map(checkBoxCombo2015.Bobby, checkBoxData)
		self.filterCombo.addItems(checkBoxData)
		self.filterCombo.checkStateChanged.connect(lambda *x: self._loadFilteredRows())
		layout.addWidget(self.filterCombo)

##		self.filterBoxes = {}
##		for direction, qs_key, ms_key, label, shortname in msproject_sync.SYNC_COLUMNS:
##			cb = self.filterBoxes[qs_key] = _add_checkbox(label)
##			layout.addWidget(cb)

		self.f_text = QtGui.QLineEdit()
		self.f_text.setPlaceholderText('Search...')
		self.b_search = QtGui.QPushButton('Search')
		self.b_search.setToolTip('Search task name/values')
		self.b_search.clicked.connect(self._loadFilteredRows)
		self.f_text.hide()
		self.b_search.hide()
		layout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                                 QtGui.QSizePolicy.Minimum))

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
		                 'ms_value': 100,
		                 'ms_value_old': 100,
		                 'qs_key': 63,
		                 'qs_value': 100,
		                 'qshot_task_name': 163,
		                 'step': 50}

		for code, name, typ, editable, hidden in [
	        ('id',              '', 'str', False, True),
	        ('attribute',       '', 'str', False, True),
	        #('direction',      '', 'str', False),
	        ('ms_task_name',    '', 'str', False, False),
	        ('qshot_task_name', '', 'str', False, False),
	        ('step',            '', 'str', False, False),
	        ('ms_key',          '', 'str', False, False),
	        ('qs_key',          '', 'str', False, False),
	        ('qs_value',        '', 'str', True,  False),
	        ('ms_value_old',    '', 'str', False, False),
	        ('ms_value',        'Ms Value New',
		                            'str', True,  False),
	        #('comment',         '', 'str', False, False)
	        ]:
			if not name:
				name = '' + ' '.join([x.capitalize() for x in code.split('_')])
			columns.append({
		        'code': code,
		        'nicename': name,
		        'name': name,
		        'datatype': typ,
		        'hidden': hidden,
		        'editable': editable,
		        'width': column_widths.get(code, 50)
		    })
			from qshot.qt.color import namedColors
			if code.startswith('qs'):
				columns[-1]['textColor'] = namedColors.sky_blue_light
			elif code == 'ms_value_old':
				columns[-1]['textColor'] = namedColors.lawn_green
			elif code.startswith('ms'):
				columns[-1]['textColor'] = namedColors.viridian_light

		self.grid = Controller(None,
		                       classes = {
		                           'GridContextMenuX': ViewContextMenu,},
		                       lazy = False,
		                       name = 'qshot_eventlog',
		                       app_id = ['qshot', 'eventlog'],
		                       columnConfig = columns)
		def signal_command(what, x):
			if what=='sync_to_project':
				self.save(direction='qs_to_ms', **x)
		self.grid.signal_command_view.connect(signal_command)

	def load(self, *x):
		what = self.whatCombo.currentText()
		if not what:
			self.grid.clear()
			return

		project, entity_type = what.split(' ')

		reload(msproject_sync)
		self.tasklist = msproject_sync.MsToQshot(entity_type, project, lazy=True)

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
			#row = change.__s
			data.append(change)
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
		self._loadFilteredRows()

##		if self.tasklist.orphan_records_by_step:
##			text = []
##			for step, tasks in self.tasklist.orphan_records_by_step.items():
##				text.append('\nFound %i qShot %s tasks with no match in csv:' % (len(tasks), step))
##				for t in tasks:
##					text.append('\t{code:<30}{usernames:<12}{status}'.format(**t.extract()))
##			self.orphans.setPlainText('\n'.join(text))
##		else:
##			self.orphans.setPlainText('')

	def _loadFilteredRows(self, *x):
		rows = self.filteredRows()
		self.grid.updateView(rows)

	def filteredRows(self):
		columns = [x.code for x in self.filterCombo.checkedData()]
		text = self.f_text.text()

		filtered = []
		for row in self.data:
			if text:
				from qshot.api.shot import shot_searchstring
				text = expand_shotname(text.replace('*','%'))
				text = text.replace('%','*')
				if not any([fnmatch.fnmatch(str(row[x]), '*'+text.lower()+'*') \
					        for x in ('qshot_task_name','ms_value','qs_value')]):
					continue

			if row['qs_key'] not in columns:
				continue

			filtered.append(row)
		return filtered

	def keyPressEvent(self, event):
		keyPress = QtCore.QEvent.KeyPress
		if event.type() == keyPress and event.key() in (Qt.Key_Enter, Qt.Key_Return):
			self._loadFilteredRows()
		super(ChangeList, self).keyPressEvent(event)


	def save(self, direction, selectedOnly=False):
		if direction == 'qs_to_ms':
			if selectedOnly:
				message = ('This will update the currently open Microsoft Project\n'
					       ' file with values from Qshot for the selected rows.\n\n'
				           ' Are you sure you want to continue?')
			else:
				message = ('This will update the currently open Microsoft Project\n'
					       ' file with values from Qshot for all visible rows.\n\n'
				           ' Are you sure you want to continue?')
		else:
			message = ('This will update Qshot with values from the currently open '
			           'Microsoft Project. Changes can NOT be undone. Are you sure you want to continue?')

		reply = QtGui.QMessageBox.question(self, 'You sure about this?', message,
	                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
	                        QtGui.QMessageBox.Yes)
		if reply==QtGui.QMessageBox.No:
			return

		tm = time.time()
		if selectedOnly:
			filteredRows = self.grid.selectedData()
		else:
			filteredRows = self.filteredRows()
		result = self.tasklist.sync_to_project(filteredRowsHack=filteredRows)
		tm = time.time()-tm

		#message = 'Updated %i tasks in %i seconds' % (len(result), tm)

		#QtGui.QMessageBox.information(self, "Happy Monkey",  result,
		#                              QtGui.QMessageBox.Ok)
		# self.load()

		msgBox = QtGui.QMessageBox(self)
		msgBox.setText('Fuck yeah, man!')
		msgBox.addButton(QtGui.QPushButton('Awesome'), QtGui.QMessageBox.RejectRole)
		msgBox.addButton(QtGui.QPushButton('Nice'), QtGui.QMessageBox.NoRole)
		msgBox.addButton(QtGui.QPushButton('Qshot Rulez'), QtGui.QMessageBox.YesRole)
		msgBox.addButton(QtGui.QPushButton("Nice going, daddy'o"), QtGui.QMessageBox.AcceptRole)
		#msgBox.addButton(QtGui.QPushButton('Ok'), QtGui.QMessageBox.RejectRole)
		import pprint
		msgBox.setDetailedText(pprint.pformat(result))
		ret = msgBox.exec_()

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

import qshot.gui.menus
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	def add_items_first(self):
		self.makeAction('Sync to Project (all)',# % conf.nicename,
		                lambda *x: self.signal_command.emit('sync_to_project', {'selectedOnly':False}),
		                icon = qicons.logos.MicrosoftProject.QIcon)
		self.makeAction('Sync to Project (selected)',# % conf.nicename,
		                lambda *x: self.signal_command.emit('sync_to_project', {'selectedOnly':True}),
		                icon = qicons.logos.MicrosoftProject.QIcon)

	def add_items_last(self):
		pass


if __name__=='__main__':
	main()