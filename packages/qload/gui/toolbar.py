from __future__ import division, print_function as _print_function
import sys
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qtwidgets as qtw
import qshot.qt.qtwidgets2 as qtw2
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
import qshot.gui.misc
import qshot.lib.debug

from qload.actions import _ACTIONS, _tooltip
from qload.constants import HOOKS
import qload.constants as c


class QLoadToolBar(QtGui.QToolBar):
	signal_command = QtCore.Signal(str)
	def __init__(self, parent, options):
		assert parent is not None
		super(QLoadToolBar, self).__init__(parent)
		self._options = options
		self._addActions()

	def _addActions(self):
		def emit(x):
			self.signal_command.emit(x)
		actions = self._actions = qshot.odict()

		actions['open_parent'] = \
			qth.makeAction(self, 'Folder',
				           lambda: emit('open_parent'),
				           ima.icon2('fa.folder-open', scale_factor=0.8),
				           shortcut = 'Altt+F',
				           tooltip = 'Open parent folder')

		for op in (HOOKS.create_file,
				   HOOKS.launch_file,
				   HOOKS.open_file,
				   #HOOKS.import_file,
				   HOOKS.reference_workfile,
				   HOOKS.reference_pubfile):
			ac = _ACTIONS[op].copy()
			if op==HOOKS.reference_workfile:
				ac['label'] =  'Ref ma'
			elif op==HOOKS.reference_pubfile:
				ac['label'] =  'Ref mb'
			actions[op] = qth.makeAction(self,
						                 callback = lambda x, op=op: emit(op),
						                 **ac)

		if not c.MAYA:
			actions[HOOKS.register_existing_file] = \
				qth.makeAction(self,
						       callback=lambda: emit(HOOKS.register_existing_file),
						       **_ACTIONS[HOOKS.register_existing_file])

		if self._options['show_snapshot_action']:
			actions[HOOKS.save_snapshot] = \
			    qth.makeAction(self, 'Snapshot',
			                   lambda: emit(HOOKS.save_snapshot),
			                   qicons.actions.save_blue,
			                   shortcut = 'Ctrl+S',
			                   tooltip = _tooltip(HOOKS.save_snapshot,
			                                      'Save a snapshot of currently open file'))

		if self._options['show_publish_action']:
			actions[HOOKS.publish] = \
				qth.makeAction(self, 'Publish...',
				               lambda: emit(HOOKS.publish),
				               qicons.qshot.qpublish16,
				               shortcut = 'Ctrl+U',
				               tooltip = _tooltip(HOOKS.publish,
				                                  'Publish currently open file'))

		##from qshot.qt.widgets.busySpinner import Busy_Indicator_Widget
		##self._busySpinnner = Busy_Indicator_Widget(self)
		##self._busySpinnner.hide()
		##self.addWidget(self._busySpinnner)

		self._spacer = QtGui.QWidget(self)
		self._spacer.setSizePolicy(QtGui.QSizePolicy.Expanding,QtGui.QSizePolicy.Preferred)
		self.addWidget(self._spacer)

		if self._options['show_new_asset_action']:
			# Probably not in use
			qshot.RAISE_HELL('show_new_asset_action')
			actions['new_asset'] = \
			    qth.makeAction(self, 'New Asset',
			                   self.cmd_create_MOVE_THIS_WHERE_IT_BELONGS,
			                   qicons.actions.new,
			                   shortcut = 'Ctrl+N',
			                   tooltip = _tooltip('', 'Create a new Asset in Qshot'))

		actions[HOOKS.create_thumbnail] = \
			qth.makeAction(self, 'Thumbnail',
				           lambda: emit(HOOKS.create_thumbnail),
				           qicons.film.camera_negative,
				           shortcut = 'Ctrl+T',
				           tooltip = _tooltip(HOOKS.create_thumbnail,
				                              'Create a screengrab to use as thumbnail'))

		actions['add_favorite'] = qth.makeAction(self, 'Add to Favorites',
												 lambda: emit('add_favorite'),
												 ima.icon2('heart', scale_factor=0.8))
		for ac in actions.values():
			ac._TEXT = ac.text()

		self.orientationChanged.connect(self._onOrientationChanged)

		if qshot.DEBUGMODE:
			def labl():
				l = QtGui.QLabel(' ')
				l.setMaximumHeight(10)
				self.addWidget(l)
			self.reloadButton = qshot.lib.debug.build_reload_button(self)
			self.addWidget(self.reloadButton)
			labl()

			self.wingButton = qshot.lib.debug.build_wing_button(self)
			self.addWidget(self.wingButton)
			labl()

			self.logButton = qshot.lib.debug.build_logwindow_button(self)
			self.addWidget(self.logButton)
			labl()

			##self.restartButton = qtw.PushButton(self, '',
			##	                                qicons.actions.undo_grey_16.QIcon,
			##	                                flat=True, fixedSize=(20,20),
			##	                                parentLayout=self,
			##	                                clicked=lambda: self.signal_command.emit('reload_app'))

		self.reloadButton =  qtw2.PushButton(self, ' Reload',
		                                     clicked=lambda *x: emit('pleaseReloadDearSir'),
		                                     icon=qicons.actions.reload.QIcon,
		                                     flat=True, fixedSize=(60,20),
		                                     parentLayout=self)

	def _addCreateReferenceAction(self, emit, actions):
		menu = QtGui.QMenu(self)
		qth.makeAction(menu, 'Reference Default File (rig.mb)',
				       lambda *x: emit(HOOKS.reference_default),
				       icon=qicons.filetypes.ma)
		qth.makeAction(menu, 'Reference WorkFile (ma)',
				       lambda *x: emit(HOOKS.reference_workfile),
				       icon=qicons.filetypes.ma)
		qth.makeAction(menu, 'Reference PubFile (mb)',
				       lambda *x: emit(HOOKS.reference_pubfile),
				       icon=qicons.filetypes.mb)
		def showMenu(toolbar):
			menu.move(toolbar.cursor().pos())
			menu.show()

		button = self.widgetForAction(actions[HOOKS.reference_default])
		button.setMenu(menu)

	def _onOrientationChanged(self, orientation):
		if orientation==1:
			self.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
			self.parent().centralWidget().setContentsMargins(0,0,0,0)# ltrb
		else:
			self.setToolButtonStyle(Qt.ToolButtonIconOnly)
			self.parent().centralWidget().setContentsMargins(0,10,0,0)# ltbg

	def cmd_create_MOVE_THIS_WHERE_IT_BELONGS(self):
		appi = qshot.core.get_app_from_parent(self)
		import qshot.gui.create_entities as cr
		gui = cr.show_dialog(self, 'Asset', project=self.parent().appi.project['code'])
		gui.after_save.connect(lambda x: appi._on_assets_created(x))

		self.window.assetList.load(self.project['code'])
		self.createEntity = []
		self.createEntity.append(gui)

	def resizeEvent(self, event):
		##print(self.width(), self.sizeHint())
		for ac in self._actions.values():
			ac.setText(ac._TEXT)
		if self.width() < self.sizeHint().width():
			actions = list(self._actions.values())
			actions.reverse()
			i = 0
			while self.width() < self.sizeHint().width() and i<len(self._actions):
				actions[i].setText('')
				i += 1

		super(QLoadToolBar, self).resizeEvent(event)


class DebugMenu(qshot.gui.misc.DebugMenu):
	# FixMe: Some of these commands are out of date
	signal_command = QtCore.Signal(str, dict)
	def __init__(self, parent):
		QtGui.QMenu.__init__(self, parent)
		self.DICT = self.__dict__

		qth.makeAction(self, 'Restart',
				       lambda: self.signal_command.emit('restart',{'pyw':False}),
				       qicons.actions.undo_grey_16)

		qth.makeAction(self, 'Reload Scripts',
				       lambda: self.signal_command.emit('reload_scripts',{}),
				       qicons.actions.refresh)

		qth.makeAction(self, 'Wing Debug',
				       lambda: self.signal_command.emit('wing_debug',{}),
				       r"C:\qvisten_pipeline\qshot\qshot\apps\qtray\icons\wingIDE.png")

		qth.makeAction(self, 'Show Log Window',
				       lambda: self.signal_command.emit('show_logwindow',{}),
				       qicons.icons.log)
		self.addSeparator()
		qth.makeAction(self, 'Restore Defaults',
				       lambda: self.signal_command.emit('restore_defaults',{}),
				       qicons.actions.undo_grey_16)

		self.addSeparator()
		qth.makeAction(self, 'Show Shell',
				       lambda: self.signal_command.emit('show_spydershell',{}),
				       qicons.icons.command_prompt_16)
		qth.makeAction(self, 'Add Widget Tooltips',
				       lambda: self.signal_command.emit('add_widget_tooltips',{}),
				       qicons.icons.info_12)

		self.addSeparator()
		qth.makeAction(self, 'Restart',
				       lambda: self.signal_command.emit('restart',{}),
				       qicons.actions.undo_blue_16)
		qth.makeAction(self, 'About Qshot Loader...',
				       lambda: qshot.gui.misc.show_about_qshot(self),
				       qicons.icons.very_happy)