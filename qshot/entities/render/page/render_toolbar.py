import os
from qshot.entities.shot.page.shot_toolbar import *
import qshot.qt.qtwidgets as qtw

class ToolBar(ToolBar):
	page_type = 'Render'
	def __init__(self, *args, **kwargs):
		super(ToolBar, self).__init__(*args, **kwargs)

	def add_items(self):
		self._qubeButt = qtw.PushButton(self, '',
		                                 icon=qicons.logos.qube.getQIcon(),
		                                 fixedSize = (24,24),
		                                 objectName='startQube',
		                                 tip = 'Start Qube',
		                                 flat = True,
		                                 clicked=lambda x: self.startQube('the_old_one_we_can_actually_use'),
		                                 parentLayout=self)

		self.openButton = qtw.PushButton(self, '',
		                                 icon=qicons.folder_open.getQIcon(),
		                                 objectName='qubeOpenDir',
		                                 fixedSize = (24,24),
		                                 flat = True,
		                                 tip = 'Open render folder',
		                                 clicked=lambda x: self.signal_command.emit('qube_opendir', {}),
		                                 parentLayout=self)

		self.openButton = qtw.PushButton(self, '',
		                                 icon=qicons.film.play_smallArrow_darktheme.getQIcon(),
		                                 objectName='qubePlay',
		                                 fixedSize = (24,24),
		                                 flat = True,
		                                 tip = 'Play in Rv',
		                                 clicked=lambda x: self.signal_command.emit('qube_play', {}),
		                                 parentLayout=self)

		self.addWidget(QtGui.QLabel('  '))

##		self.fartViewButt = QtGui.QPushButton(' Start ArtistView ')
##		self.fartViewButt.setIcon(qicons.logos.qube_artistview.getQIcon())
##		self.fartViewButt.clicked.connect(lambda x: self.startQube('the_useless_new_one'))
##		self.addWidget(self.fartViewButt)
##
####		self.addWidget(QtGui.QLabel('  '))
##		self.arnoldCheckBox = QtGui.QCheckBox('Render Only ')
##		self.arnoldCheckBox.setChecked(self.project['code'] != 'solan3')
##		self.addWidget(self.arnoldCheckBox)
##		self.last7daysCheckBox = QtGui.QCheckBox('Last 7 Days  ')
##		self.addWidget(self.last7daysCheckBox)
##
##		self.limitShots = QtGui.QCheckBox('Show maximum')
##		self.limitShots.setChecked(True)
##		self.limitShotsSpin = QtGui.QSpinBox()
##		self.limitShotsSpin.setValue(10)
##		self.limitShotsSpin.setMaximum(255)
##		#self.limitShotsSpin.setEnabled(False)
##		self.limitShots.clicked.connect(lambda x: self.limitShotsSpin.setEnabled(x))
##
##
##		self.addWidget(self.limitShots)
##		self.addWidget(self.limitShotsSpin)
##		self.addWidget(QtGui.QLabel(' shots'))
##
##		self.arnoldCheckBox.clicked.connect(lambda *x: self.signal_reload_grid.emit())
##		self.last7daysCheckBox.clicked.connect(lambda *x: self.signal_reload_grid.emit())
##		self.limitShots.clicked.connect(lambda *x: self.signal_reload_grid.emit())
##		self.limitShotsSpin.valueChanged.connect(lambda *x: self.signal_reload_grid.emit())
##
##		self.arnoldCheckBox.hide()
##		self.last7daysCheckBox.hide()
##		self.limitShots.hide()
##		self.limitShotsSpin.hide()

	def getFilters(self):
		return {}
		filters = {'arnold_only': self.arnoldCheckBox.isChecked(),
		           'last_7_days': self.last7daysCheckBox.isChecked(),
		           'limit_shots': None,
		           'limit_shots_value': self.limitShotsSpin.value()}
		if self.limitShots.isChecked():
			filters['limit_shots'] = self.limitShotsSpin.value()
		return filters

	def qubeCommand(self, what):
		import qshot.programs.qube.commands as qcmd
		ids = [x['id'] for x in self.APP()]

		if what=='opendir':
			reload(qcmd)
			found, missing = qcmd.open_outputdir(ids[:10])
			if missing:
				QtGui.QMessageBox.information(self, 'Qube',
					                          'Could not find\n'+'\n'.join(missing),
					                          QtGui.QMessageBox.Ok)
			return

		if what=='play':
			reload(qcmd)
			result = qcmd.play(ids)
			if not result:
				QtGui.QMessageBox.information(self, 'Qube',
					                          'Could not find footage',
					                          QtGui.QMessageBox.Ok)
			return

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
			self.arnoldCheckBox.setChecked(settings.get('arnold_only', False))
			self.last7daysCheckBox.setChecked(settings.get('last_7_days', False))
			self.limitShots.setChecked(settings.get('limit_shots') is not None)
			if settings.get('limit_shots_value'):
				self.limitShotsSpin.setValue(settings.get('limit_shots_value'))
		return settings


	def showHelp(self):
		text = """
<b>Cpu Avg</b>: Average minutes spent rendering - including retries.<br>
When the number is higher than <i>work_avg</i>, it indicates that the<br>
shot has been failing on the farm.<br><br>
<b>Work Avg</b>: Minutes spent rendering - not including retries.<br><br>
<b>Cpu Hours</b>: Total hours spent rendering - including retries."""
		QtGui.QMessageBox.information(self, 'Help', text,
		                              QtGui.QMessageBox.Ok)