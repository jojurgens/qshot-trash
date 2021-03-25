# -*- coding: utf-8 -*-

from __future__ import print_function

import qshot
import qshot.loggers2 as loggers
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.programs.dragon.config as dragon_config


class SlateForm(QtGui.QWidget):#, shotform._FormBase):
	shootFrameSignal = QtCore.Signal()
	slateUpdatedSignal = QtCore.Signal(dict)
	setSlateStatusSignal = QtCore.Signal(str)
	refreshPaths = QtCore.Signal()

	_log = loggers.getLogger(__name__+'.SlateForm')

	def __init__(self, daddy):
		self._log.debug('')
		super(SlateForm, self).__init__(daddy)
		self.DICT = self.__dict__
		self.form = self
		self.DADDY = daddy
		self._setting_initial_values = False
		self.takes = None
		self.current_take = None
		self._slateValues = {}

		self._build()
		self._connectSlots()


	def _build(self):
		self._log.debug('')
		import qshot.sm.qtake.ui.slatebox_ui as slatebox_ui
		self.gui = slatebox_ui.Ui_Form()
		self.gui.setupUi(self)

		self.gui.w_animator.view().setMinimumWidth(100)
		self.gui.w_animator.view().setMinimumHeight(125)
		self.gui.w_aperture.view().setMinimumHeight(320)
		self.gui.w_lens.view().setMinimumHeight(525)
		self.gui.w_camera.view().setMinimumHeight(330)
		self.gui.w_camera.view().setMinimumWidth(120)

		self.gui.w_hdri._setStuff(self.DADDY.app, 'hdri')
		self.gui.w_setup._setStuff(self.DADDY.app, 'setup')
		self.gui.createLightSetupButton.clicked.connect(self.createLightSetup)
		self.gui.createUnitSetupButton.clicked.connect(self.createUnitSetup)
		self.gui.openUnitSetupFolderButton.clicked.connect(lambda *x: self.openSetupdir('unit'))
		self.gui.openLightSetupFolderButton.clicked.connect(lambda *x: self.openSetupdir('light'))
		self.gui.warningLabel.hide()
		self.gui.openUnitSetupFolderButton.setIcon(qicons.actions.nounproject_folder_open.QIcon)
		self.gui.openLightSetupFolderButton.setIcon(qicons.actions.nounproject_folder_open.QIcon)

		self.gui.w_location.currentIndexChanged.connect(lambda x: self.refreshPaths.emit())
		self.gui.w_status.hide()
		self.gui.w_moved.hide()
		self.gui.w_location.hide()
		self._populateCombos()

	def _populateCombos(self):
		self._log.debug('')
		for combo, values in (
			(self.gui.w_camera, ['31', '32', '33', '34', '35', '36']),
			(self.gui.w_lens, dragon_config.get_lenses()),
			(self.gui.w_machine, ['KR-SM01', 'KR-SM02', 'KR-SM03', 'KR-SM04']),
			(self.gui.w_lighting_camera, ['Morten', 'Niels']),
			(self.gui.w_camera_assistant, [u'Ørjan', 'Hilde-Marie', 'Lars']),
			):

			combo.clear()
			combo.addItem('')
			[combo.addItem(v) for v in values]

		self.gui.w_hdri.populate(self.DADDY.app, 'hdri')
		self.gui.w_setup.populate(self.DADDY.app, 'setup')

	def _connectSlots(self):
		from qshot.qt.delayedSignalProxy import SignalProxy
		self._log.debug('')
		self._signalProxies = []
		for name, widget in self._slateFormWidgets().items():
			if name in ('location', ):
				continue
			if isinstance(widget, QtGui.QCheckBox):
				widget.clicked.connect(
					lambda v, k=name: self._emitValuesChanged(k, v))
				continue
			elif isinstance(widget, QtGui.QComboBox):
				widget.currentIndexChanged.connect(
					lambda v, k=name: self._emitValuesChanged(k, v))
				if widget.lineEdit() is not None:
					signal = widget.lineEdit().textEdited
			elif isinstance(widget, QtGui.QLineEdit):
				signal = widget.textEdited
			else:
				signal = widget.valueChanged

			##print('Setup delayed signal for %s, %s' % (name, signal))
			delayedSignal = SignalProxy(self, signal, delay=0.9,
										slot=lambda v, k=name: self._emitValuesChanged(k, v))
			self._signalProxies.append(delayedSignal)

		self.click = Click(self)
		self.gui.button_shoot.clicked[bool].connect(
			lambda *x: self.shootFrameSignal.emit())

		self.gui.status1.clicked.connect(lambda x: self._setSlateStatusButtons(1))
		self.gui.status2.clicked.connect(lambda x: self._setSlateStatusButtons(2))
		self.gui.status3.clicked.connect(lambda x: self._setSlateStatusButtons(3))


	def widgets(self):
		widgets = dict((name[2:], widget) \
		               for name, widget in self.gui.__dict__.items() \
		               if name.startswith('w_'))
		return widgets
	_slateFormWidgets = widgets

	def setValues(self, slate):
		self._log.debug('')
		self._slateValues = {}
		for k, v in slate.items():
			widget = getattr(self.gui, 'w_'+k, None)
			if widget is not None:
				if isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox)) and v in (None, '', 0):
					v = -1
				elif isinstance(widget, QtGui.QComboBox) and isinstance(v, (float, long, int)):
					v = str(v)
				qth.setValue2(widget, v, useSetValueMethod=True)
				self._slateValues[k] = v

		thumbnail = slate.get('thumbnail')
		if not thumbnail and '_thumbnail' in slate:
			import qshot.thumbnail
			thumbnail = qshot.thumbnail.extract_thumbnail(slate, sql=True)
		if thumbnail and thumbnail!='not_extracted':
			self.gui.button_shoot.setSource(thumbnail['thumbnail'],
											thumbnail['filmstrip'])
		else:
			import qshot
			self.gui.button_shoot.setIcon(
				qicons.Icon(qshot.storage(what='placeholders')
							+"/IndianHeadTestPattern16x9.png").getQIcon())

		self._setting_initial_values = False
		self._setSlateStatusButtons(None)
		#self.gui.w_moved.setEnabled(slate['local_shoot'] or False)

	_setSlateFormValues = setValues

	def _setSlateStatusButtons(self, button=None):
		self._log.debug('')
		def setButton(button, text, icon, enabled=True, checked=False):
			qicon = QtGui.QIcon()
			qicon.addPixmap(QtGui.QPixmap(icon))
			button.setIcon(qicon)
			button.setText(text)
			button.setEnabled(enabled)
			button.setChecked(checked)
		status = self._slateValues['status'].lower()

		if status in ('apr', 'fin') and button==1:
			msg = """This slate has been marked as approved/final, so if you
resume shooting, things may get messy. If the footage
has already been denoised, make sure that denoise is run
again, and that anyone who needs to know is in on this.

Do you still want to resume shooting?"""
			ask = QtGui.QMessageBox.question(self, 'Resume Shooting', msg,
											 QtGui.QMessageBox.Yes | QtGui.QMessageBox.No)
			if ask==QtGui.QMessageBox.Yes:
				status = 'ip'
			else:
				return
			status='ip'

		if status in ('wtg', 'rdy', 'new', '', None) and button==1:
			status='ip'
		elif status=='ip' and button==2:
			status = 'hld'
		elif status=='hld' and button==1:
			status = 'ip'
		elif button==3:
			ask = QtGui.QMessageBox.question(self, 'Finish shoot',
											 'Are you sure you want to finish this slate?',
											 QtGui.QMessageBox.Yes | QtGui.QMessageBox.No)
			if ask==QtGui.QMessageBox.Yes:
				status = 'apr'

		if status in ('wtg', 'rdy', '', None) and button==1:
			setButton(self.gui.status1, 'Start Slate', ':/status_shotgun/rdy', True, False)
			setButton(self.gui.status2, 'Pause Slate', ':/status_qshot/smhld', False, False)
			setButton(self.gui.status3, 'Finish Slate', ':/status_shotgun/apr', False, False)
		elif status in ('ip',):
			setButton(self.gui.status1, 'Shooting', ':/status_shotgun/ip', True, True)
			setButton(self.gui.status2, 'Pause Slate', ':/status_qshot/smhld', True, False)
			setButton(self.gui.status3, 'Finish Slate', ':/status_shotgun/apr', True, False)
		elif status in ('hld',):
			setButton(self.gui.status1, 'Resume', ':/status_shotgun/', True, False)
			setButton(self.gui.status2, 'Paused', ':/status_qshot/smhld', True, True)
			setButton(self.gui.status3, 'Finish Slate', ':/status_shotgun/apr', False, False)
		elif status in ('apr','fin'):
			setButton(self.gui.status1, 'Resume', ':/status_shotgun/', True, False)
			setButton(self.gui.status2, 'Pause Slate', ':/status_qshot/smhld', False, False)
			if status=='fin':
				setButton(self.gui.status3, 'Approved', ':/status_shotgun/fin', True, True)
			else:
				setButton(self.gui.status3, 'Approved', ':/status_shotgun/apr', True, True)

		if status!=self._slateValues['status']:
			self.gui.w_status.setText(status)
			self._emitValuesChanged('status', status)

	def slateButtonClicked(self, which):
		self._log.nag('')
		if which==1:
			if self._slateValues['status'] in ('wtg', 'rdy', '', None):
				self._emitValuesChanged('status', {'status': 'ip'})
				self._setSlateStatusButtons('ip')

	def values(self, changedOnly=False):
		self._log.nag('')
		values = {}
		warn = False
		for name, widget in self.gui.__dict__.items():
			if name.startswith('w_'):
				if hasattr(widget, 'getValue'):
					values[name[2:]] = widget.getValue()
				else:
					values[name[2:]] = qth.getValue(widget)
		for k in ('aperture', 'focus_dist'):
			if values[k]:
				try:
					values[k] = float(values[k].replace(',','.'))
					self.widgets()[k].setStyleSheet('')
				except:
					warn = True
					#qshot.report_message("Tried to set %s to '%s'sd" % (k, values[k]))
					self.widgets()[k].setStyleSheet('color: red')
			else:
				values[k] = 0
		values['rotate'] = 180 if values['rotate'] else 0

		if changedOnly:
			for k, v in values.items():
				if self._slateValues.get(k) == v:
					values.pop(k)
		self.showWarning(warn)
		return values
	_getSlateFormValues = values

	def showWarning(self, state):
		self._log.debug('')
		self.gui.warningLabel.setVisible(state)

	def get(self, key, default=-666):
		qshot.RAISE_HELL('SlateForm.get()')
		self._log.debug('')
		values = self._getSlateFormValues()
		if key not in values and default==-666:
			raise KeyError('%s #9398'%key)
		return values.get(key, default)

	def _emitValuesChanged(self, name, value):
		for k in ('aperture', 'focus_dist'):
			w = getattr(self.gui, 'w_'+k)
			v = qth.getValue(w)
			if ',' in v:
				qth.setValue2(w, v.replace(',', '.'))
		values = self._getSlateFormValues(changedOnly=True)

		self._log.debug(u'Emit changes: %s (triggered by %s widget)' % (values, name))
		self._slateValues.update(values)
		self.slateUpdatedSignal.emit(values)

	def scan_scene(self, refresh_thumbnail=None):
		self._log.debug('')
		import qshot.sm.footage.scan_scene as scan
		reload(scan)
		scan.scan_takedir(self.current_take)
		self.DADDY.take_saved.emit(self.current_take)
		# just do it, blah blah blah
		from qshot.sql.model import Take
		take = Take.find_one(Take.id==self.current_take['id'])
		status = {
			'ip': 'In Progress',
			'rdy': 'Ready'
			}.get(take.status, take.status)

	def createLightSetup(self):
		self._log.debug('')
		def onLightSetupCreated(setup):
			self.gui.w_hdri.populate(self.DADDY.app, 'hdri')
			self.gui.w_hdri.setValue(setup['code'])

		import qshot.entities.smlightsetup.page.smlightsetup_actions as ac
		dlg = ac.CreateLightSetupDialog(self)
		dlg.setupCreated.connect(onLightSetupCreated)
		dlg.exec_()

	def createUnitSetup(self):
		self._log.debug('')
		def onUnitSetupCreated(setup):
			self.gui.w_setup.populate(self.DADDY.app, 'setup')
			self.gui.w_setup.setValue(setup['code'])

		import qshot.entities.smunitsetup.page.smunitsetup_actions as ac
		dlg = ac.CreateUnitSetupDialog(self)
		dlg.setupCreated.connect(onUnitSetupCreated)
		dlg.exec_()

	def openSetupdir(self, what):
		self._log.debug('')
		self.DADDY.app.open_setupdir(what)



class Click(QtCore.QObject):
	def __init__(self, soundFile, parent=None):
		super(Click, self).__init__(parent)

		self.soundFile = soundFile
		from PyQt4.phonon import Phonon
		self.mediaObject = Phonon.MediaObject(self)
		self._audioOutput = Phonon.AudioOutput(Phonon.MusicCategory, self)
		self._path = Phonon.createPath(self.mediaObject, self._audioOutput)
		from window import RESOURCES
		self.mediaSource = Phonon.MediaSource(RESOURCES + 'cameraClick.mp3') # camera-shutter-click-03.mp3
		self.mediaObject.setCurrentSource(self.mediaSource)

	def play(self):
		self.mediaObject.stop()
		self.mediaObject.seek(0)
		self.mediaObject.play()

class SetupCombo(QtGui.QComboBox):
	def __init__(self, parent):
		QtGui.QComboBox.__init__(self, parent)
		self.view().setMinimumWidth(400)

	def _setStuff(self, app, column):
		self.app = app
		self.column = column
		self.enttype = 'SmLightSetup' if column in ('hdri', 'lightsetup_id') else 'SmUnitSetup'

	def populate(self, app, column):
		lightSetups = qshot.api.find(self.enttype, projectname='kardemommeby', map_entity=False)
		lightSetups = sorted(lightSetups, key=lambda x: x['id'])
		lightSetups.reverse()

		self.clear()
		self.addItem('')
		for setup in lightSetups:
			text = ('%s (Unit %i, %s)' % (setup['code'], setup['unit'],
										  setup['created_at'].strftime('%b %d %H:%M')))
			item = QtGui.QStandardItem(text)
			item.setData(setup, Qt.UserRole)
			self.model().appendRow(item)

	def setValue(self, value):
		self.setCurrentIndex(0)
		comboItems = [self.itemText(i) for i in range(self.count())]
		for i, it in enumerate(comboItems):
			if it.startswith(value+' (Unit'):
				self.setCurrentIndex(i)
				break

	def getValue(self):
		#return self.itemData(0, Qt.UserRole)
		return self.currentText().split(' (')[0]