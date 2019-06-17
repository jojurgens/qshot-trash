import os, time
import datetime as dt
from qshot import constants as c
from qshot.entities.shot.page.shot_toolbar import *
import qshot.qt.qtwidgets as qtw
import qshot.qt.qtwidgets2 as qtw2

class ToolBar(ToolBar):
	page_type = 'Render'
	def __init__(self, *args, **kwargs):
		super(ToolBar, self).__init__(*args, **kwargs)

		for b in ('setView_cards', 'setView_grid', 'setviewLayout_box'):
			self.view_buttons.buttons[b].hide()

	def _addToolBarItems(self):
		isRenderPage = self.config_page['is_subtab'] is False
		self._qubeButt = qtw.PushButton(self, 'Qube' if isRenderPage else '',
		                                 icon = qicons.logos.qube.getQIcon(),
		                                 objectName = 'startQube',
		                                 tip = 'Start Qube',
		                                 flat = True,
		                                 clicked=lambda x: self.startQube('the_old_one_we_can_actually_use'),
		                                 parentLayout=self)

		self.openButton = qtw.PushButton(self, 'Source Folder' if isRenderPage else '',
		                                 icon=qicons.folder_open.getQIcon(),
		                                 objectName = 'qubeOpenSourceDir',
		                                 flat = True,
		                                 tip = 'Open source folder',
		                                 clicked=lambda x: self.signal_command.emit(c.qube_open_sourcedir, {}),
		                                 parentLayout=self)

		self.openButton = qtw.PushButton(self, 'Output Folder' if isRenderPage else '',
		                                 icon=qicons.folder_open.getQIcon(),
		                                 objectName = 'qubeOpenOutDir',
		                                 flat = True,
		                                 tip = 'Open output folder',
		                                 clicked=lambda x: self.signal_command.emit(c.qube_open_destdir, {}),
		                                 parentLayout=self)

		self.playButton = qtw.PushButton(self, 'Play' if isRenderPage else '',
		                                 icon=qicons.film.play_smallArrow_darktheme.getQIcon(),
		                                 objectName = 'qubePlay',
		                                 flat = True,
		                                 tip = 'Play in Rv',
		                                 clicked=lambda x: self.signal_command.emit(c.qube_play, {}),
		                                 parentLayout=self)
		if not isRenderPage:
			[b.setFixedSize(24,24) for b in (self._qubeButt,self.openButton, self.playButton)]

		self.addWidget(QtGui.QLabel('  '))
		self.syncLabel = SyncLabel(self)
		self.addWidget(self.syncLabel)

		if not isRenderPage:
			import qshot.entities.render.page as renderpage
			import qshot.gui.widgets.statusCombo as statusCombo

			combo = QtGui.QComboBox(self)
			combo.setObjectName(self.objectName()+'/RenderTypeCombo')
			for it in renderpage.BASIC_RENDERTYPE_FILTERS:
				combo.addItem(it['code'])
			combo.currentIndexChanged.connect(lambda *x: self.signal_reload_grid.emit())
			combo.setFixedWidth(70)
			combo.view().setMinimumWidth(140)
			self.addWidget(combo)

			self.showRenderOnlyCheckBox = \
			    qtw2.CheckBox(self, 'Render Only ',
			                  objectName = 'showRenderOnlyCheckBox',
			                  #checked = self.project['code'] != 'solan3',
			                  clicked = lambda *x: self.signal_reload_grid.emit(),
			                  parentLayout = self)
			self.excludePreviewCheckBox = \
			    qtw2.CheckBox(self, 'Hide Preview ',
			                  objectName = 'excludePreviewCheckBox',
			                  clicked = lambda *x: self.signal_reload_grid.emit(),
			                  parentLayout = self)
			self.showComplRunOnlyCheckBox = \
			    qtw2.CheckBox(self, 'Compl/Run Only ',
			                  objectName = 'showComplRunOnlyCheckBox',
			                  clicked = lambda *x: self.signal_reload_grid.emit(),
			                  parentLayout = self)
			self.last7daysCheckBox = \
			    qtw2.CheckBox(self, 'Last 7 Days ',
			                  objectName = 'last7daysCheckBox',
			                  clicked = lambda *x: self.signal_reload_grid.emit(),
			                  parentLayout = self)
			self.limitShotsCheckBox = \
			    qtw2.CheckBox(self, 'Show maximum ',
			                  checked = True,
			                  objectName = 'limitShotsCheckBox',
			                  clicked = lambda x: self.limitShotsCheckBoxSpin.setEnabled(x),
			                  parentLayout = self)

			self.limitShotsCheckBoxSpin = QtGui.QSpinBox()
			self.limitShotsCheckBoxSpin.setValue(3)
			self.limitShotsCheckBoxSpin.setMaximum(255)
			self.limitShotsCheckBoxSpin.valueChanged.connect(lambda *x: self.signal_reload_grid.emit())
			self.addWidget(self.limitShotsCheckBoxSpin)
			self.addWidget(QtGui.QLabel(' shots'))

	def getFilters(self):
		if self.config_page['page_type']=='Shot':
			return {}
		filters = {
		    'arnold_only': self.showRenderOnlyCheckBox.isChecked(),
		    'last_7_days': self.last7daysCheckBox.isChecked(),
		    'exclude_preview': self.excludePreviewCheckBox.isChecked(),
		    'exclude_failed': self.showComplRunOnlyCheckBox.isChecked(),
		    'limit_shots': None,
		    'limit_shots_value': self.limitShotsCheckBoxSpin.value()}
		if self.limitShotsCheckBox.isChecked():
			filters['limit_shots'] = self.limitShotsCheckBoxSpin.value()
		return filters

	def startQube(self, version):
		import os
		import qshot.apps.qtray.stuff as stuff
		if version == 'the_old_one_we_can_actually_use':
			os.startfile(stuff.PATHS['qube_wranglerview'])
		else:
			os.startfile(stuff.PATHS['qube_artistview'])

	@qshot.catch_errors
	def save_settings(self):
		return
		data = self.getFilters()
		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self._settings_name, data)
		return qsettings, data


	@qshot.catch_errors
	def apply_settings(self):
		return
		self._settings_name = self.project['code']+'/RenderToolBar'

		settings = QtCore.QSettings(*qshot.__id__)\
			.value('widgets///'+self._settings_name, {})
		if settings:
			self.showRenderOnlyCheckBox.setChecked(settings.get('arnold_only', False))
			self.last7daysCheckBox.setChecked(settings.get('last_7_days', False))
			self.limitShotsCheckBox.setChecked(settings.get('limit_shots') is not None)
			if settings.get('limit_shots_value'):
				self.limitShotsCheckBoxSpin.setValue(settings.get('limit_shots_value'))
		return settings


	def showHelp(self):
		text = """
<b>Cpu Minutes</b>: Average minutes spent rendering - including retries.<br>
When the number is higher than <i>Work_Avg</i>, it indicates that the<br>
shot has been failing on the farm.<br><br>
<b>Work Avg</b>: Minutes spent rendering - not including retries.<br><br>
<b>Cpu Hours</b>: Total hours spent rendering - including retries."""
		QtGui.QMessageBox.information(self, 'Help', text,
		                              QtGui.QMessageBox.Ok)


class SyncPointThread(QtCore.QThread):
	got_date = QtCore.Signal(str, str)
	def __init__(self, parent):
		super(SyncPointThread, self).__init__(parent)
		self.sleep = 60

	def run(self):
		while 1:
			time.sleep(self.sleep) # sleep first, so we don't call this straight away when page is bult
			text, tip = self._get_syncpoint_text()
			self.got_date.emit(text, tip)

	def _get_syncpoint_text(self):
		import qshot.programs.qube.qube_cache as qube_cache
		import qshot.programs.qube.qube_db as qdb
		import qshot.lib.helpers as h
		syncpoint = qdb.get_syncpoint(qube_cache.SYNCPOINT_GROUP, scoped_session=True)
		if syncpoint:
			text = syncpoint['updated_at'].strftime('Synced %H:%M')
			tooltip = syncpoint['updated_at'].strftime('Synced %A, %B %d - %H:%M')
			return text, tooltip
		else:
			return ('', '') if qshot.DEV else ('','')

class _GetSyncPointThread(QtCore.QThread):
	got_date = QtCore.Signal(str, str)
	def run(self):
		time.sleep(10)
		import qshot.programs.qube.qube_cache as qube_cache
		import qshot.programs.qube.qube_db as qdb
		syncpoint = qdb.get_syncpoint(qube_cache.SYNCPOINT_GROUP, scoped_session=True)
		if syncpoint:
			text = syncpoint['updated_at'].strftime('Synced %H:%M')
			tooltip = syncpoint['updated_at'].strftime('Synced %A, %B %d - %H:%M')
			self.got_date.emit(text, tooltip)

class SyncLabel(QtGui.QPushButton):
	def __init__(self, parent):
		super(SyncLabel, self).__init__(parent)
		self.setText('')
		self.setFixedHeight(20)
		self.setFlat(True)

		import qshot.programs.qube._qb as _qb
		if not _qb.ENABLE_QUBE:
			self.setText('Qube not available')
			self.setStyleSheet('font-weight:bold; color:red')
		else:
			self.thread = SyncPointThread(self)
			self.thread.start()
			self.thread.got_date.connect(self.update)
			self.clicked.connect(self.runSync)

		self._syncPointThread = _GetSyncPointThread(self)
		self._syncPointThread.got_date.connect(self.update)
		self._syncPointThread.start()

	def runSync(self):
		self.setText('Running Sync...')
		QtGui.QApplication.processEvents()
		QtCore.QTimer.singleShot(3000, lambda: self.setCursor(Qt.ArrowCursor))

		script = os.path.normpath(qshot.ROOT_PACKAGE + '/scripts/maintenance/run_qube_batch_scripts.py')
		start_sync = dt.datetime.now().strftime('Synced %H:%M')

		import qshot.qt.process_dialog as prc
		self.progressDialog = prc.run(self, script,
		                              autoRun=False, autoClose=True, showStartButton=False,
		                              showProgressBar=False)
		self.progressDialog[1].finished.connect(lambda: self.update(start_sync, ''))
		self.progressDialog[1].run()

	def update(self, title, tooltip):
		self.setIcon(qicons.actions.sync.QIcon)
		self.setText(title)
		self.setToolTip(tooltip)
		self.parent().signal_reload_grid.emit()