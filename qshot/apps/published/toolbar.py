# -*- coding: utf-8-*-
import sys
from qshot import odict
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qtwidgets as qtw
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.lib.spyder.icon_manager as ima
import qshot.gui.misc
import qshot.lib.debug
from actions import _ACTIONS, _tooltip
MAYA = 'maya' in sys.executable.lower() or 'qshot-dev' in __file__


class ToolBar(QtGui.QToolBar):
	signal_command = QtCore.Signal(str)
	def __init__(self, parent, options):
		assert parent is not None
		super(ToolBar, self).__init__(parent)
		self._options = options
		self._addActions()

	def _addActions(self):
		def emit(x):
##			if x in ('integrator_reference_workfile',
##					 'integrator_reference_pubfile',)
##				and nothing selected
			self.signal_command.emit(x)
		maya = 3
		if maya==1:
			maya_open = qicons.qshot.maya1_open
			maya_impr = qicons.qshot.maya1_import
			maya_refr = qicons.qshot.maya1_reference
		if maya==2:
			maya_open = qicons.qshot.maya2_open
			maya_impr = qicons.qshot.maya2_import
			maya_refr = qicons.qshot.maya2_reference
		if maya==3:
			maya_open = qicons.qshot.maya3_open
			maya_impr = qicons.qshot.maya3_import
			maya_refr = qicons.qshot.maya3_reference
		#------------------------------------------------
		actions = self._actions = odict()

		actions['open_parent'] = \
			qth.makeAction(self, 'Folder',
				           lambda: emit('open_parent'),
				           ima.icon2('fa.folder-open', scale_factor=0.8),
				           shortcut = 'Altt+F',
				           tooltip = 'Open parent folder')

		for op in ('integrator_create_file',
				   'integrator_launch_file',
				   'integrator_open_file',
				   'integrator_import_file',
				   'integrator_reference_default'):
			actions[op] = qth.makeAction(self,
						                 callback = lambda x, op=op: emit(op),
						                 **_ACTIONS[op])


##		self._addCreateReferenceAction(emit, actions)

		#self.widgetForAction(m_ui->action_NewDataType);
		#m_ui->action_NewDataType->menu()->popup(w->mapToGlobal(QPoint(0, w->height())))

		if not MAYA:
			actions['register_existing_file'] = \
				qth.makeAction(self,
						       callback=lambda: emit('register_existing_file'),
						       **_ACTIONS['register_existing_file'])

		if self._options['show_snapshot_action']:
			actions['integrator_save_snapshot'] = \
			    qth.makeAction(self, 'Snapshot',
			                   lambda: emit('integrator_save_snapshot'),
			                   qicons.actions.save_blue,
			                   shortcut = 'Ctrl+S',
			                   tooltip = _tooltip('integrator_save_snapshot',
			                                      'Save a snapshot of currently open file'))

		if self._options['show_publish_action']:
			actions['integrator_publish'] = \
				qth.makeAction(self, 'Publish...',
				               lambda: emit('integrator_publish'),
				               qicons.qshot.qpublish16,
				               shortcut = 'Ctrl+U',
				               tooltip = _tooltip('integrator_publish',
				                                  'Publish currently open file'))

		from qshot.qt.widgets.busySpinner import Busy_Indicator_Widget
		self._busySpinnner = Busy_Indicator_Widget(self)
		self._busySpinnner.hide()
		self.addWidget(self._busySpinnner)

##		actions['integrator_save_as'] = \
##		    qth.makeAction(self, 'Save As',
##		                   lambda: emit('integrator_save_as'),
##		                   qicons.actions.save_as,
##		                   shortcut = 'Shift+Ctrl+S',
##		                   tooltip = _tooltip('integrator_save_as',
##		                                     'Save current file as the default workfile for selected task'))
		#self.addSeparator()

		self._spacer = QtGui.QWidget(self)
		self._spacer.setSizePolicy(QtGui.QSizePolicy.Expanding,QtGui.QSizePolicy.Preferred)
		self.addWidget(self._spacer)

		if self._options['show_new_asset_action']:
			actions['new_asset'] = \
			    qth.makeAction(self, 'New Asset',
			                   self.cmd_create_MOVE_THIS_WHERE_IT_BELONGS,
			                   qicons.actions.new,
			                   shortcut = 'Ctrl+N',
			                   tooltip = _tooltip('',
			                                      'Create a new Asset in Qshot'))

		actions['integrator_create_thumbnail'] = \
			qth.makeAction(self, 'Thumbnail',
				           lambda: emit('integrator_create_thumbnail'),
				           qicons.film.camera_negative,
				           shortcut = 'Ctrl+T',
				           tooltip = _tooltip('integrator_create_thumbnail',
				                              'Create a screengrab to use as thumbnail'))
		for ac in actions.values():
			ac._TEXT = ac.text()

##		import qshot.apps.qtray.launcher as launcher
##		self.launcher = None
##		self._qlaunchButton = launcher.qlaunchButton(self)
##		self.addWidget(self._qlaunchButton)

		self.orientationChanged.connect(self._onOrientationChanged)

		if qshot.USERNAME in ('jo','joju'):
			self.reloadButton = qshot.lib.debug.build_reload_button(self)
			self.addWidget(self.reloadButton)

			self.wingButton = qshot.lib.debug.build_wing_button(self)
			self.addWidget(self.wingButton)

			self.restartButton = qtw.PushButton(self, '',
				                                qicons.actions.undo_grey_16.QIcon,
				                                flat=True, fixedSize=(20,20),
				                                parentLayout=self,
				                                clicked=lambda: self.signal_command.emit('reload_app'))

			self.debugButton =  qtw.PushButton(self, '',
				                               qicons.icons.firebug_16.QIcon,
				                               flat=True, fixedSize=(20,20),
				                               parentLayout=self)

##		from qshot.qt.widgets.busySpinner import Busy_Indicator_Widget
##		self_busySpinnner = Busy_Indicator_Widget(startAnimation=True)
##		self.addWidget(self_busySpinnner)

	def _addCreateReferenceAction(self, emit, actions):
		menu = QtGui.QMenu(self)
		qth.makeAction(menu, 'Reference Default File (rig.mb)',
				       lambda *x: emit('integrator_reference_default'),
				       icon=qicons.filetypes.ma)
		qth.makeAction(menu, 'Reference WorkFile (ma)',
				       lambda *x: emit('integrator_reference_workfile'),
				       icon=qicons.filetypes.ma)
		qth.makeAction(menu, 'Reference PubFile (mb)',
				       lambda *x: emit('integrator_reference_pubfile'),
				       icon=qicons.filetypes.mb)
		def showMenu(toolbar):
			menu.move(toolbar.cursor().pos())
			menu.show()

		#ac = actions['integrator_reference_file'] = \
		# qth.makeAction(self, callback=lambda: showMenu(self), **_ACTIONS['integrator_reference_file'])
		button = self.widgetForAction(actions['integrator_reference_default'])
		button.setMenu(menu)

##		for thing in self.children():
##			if isinstance(thing, QtGui.QToolButton):
##				thing.installEventFilter(self)
##
##	def eventFilter(self, widget, event):
##		#print 'piss', widget
##		if event.type() == QtCore.QEvent.Enter:
##			#print 'entered', widget
##			ac = widget.actions()[0]
##			pos = widget.mapToGlobal(widget.pos())
##			QtGui.QToolTip.showText(pos, str(pos) + '\n' + ac.toolTip(), widget)
##		if event.type() == QtCore.QEvent.Enter:
##			print 'left', widget
##		return QtGui.QToolButton.eventFilter(self, widget, event)

	def _onOrientationChanged(self, orientation):
		if orientation==1:
			self.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
			self.parent().centralWidget().setContentsMargins(0,0,0,0)# ltrb
		else:
			#self.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
			self.setToolButtonStyle(Qt.ToolButtonIconOnly)
			self.parent().centralWidget().setContentsMargins(0,10,0,0)# ltbg


	def cmd_create_MOVE_THIS_WHERE_IT_BELONGS(self):
		appi = qshot._get_app_from_parent(self)
##		def after_save(records):
##			ids = [r['id'] for r in records]
##			appi = qshot._get_app_from_parent(self)
##			appi.assets_created(records)
##			#self.filelireloadGrid(caller='cmd_create', filters=qshot.NO_VALUE,
##			#                      force_load=ids, select_rows=ids)
		import qshot.gui.create_entities as cr
		gui = cr.show_dialog(self, 'Asset', project=self.parent().appi.project['code'])
		gui.after_save.connect(lambda x: appi._on_assets_created(x))
		self.createEntity = []
		self.createEntity.append(gui)

	def resizeEvent(self, event):
		print self.width(), self.sizeHint()
		for ac in self._actions.values():
			ac.setText(ac._TEXT)
		if self.width() < self.sizeHint().width():
			actions = self._actions.values()
			actions.reverse()
			i = 0
			while self.width() < self.sizeHint().width() and i<len(self._actions):
				actions[i].setText('')
				i += 1
##		if self.width()<791:
##			self.setStyleSheet('QToolBar{spacing:0px;}')
##		else:
##			self.setStyleSheet('')

		super(ToolBar, self).resizeEvent(event)




class DebugMenu(qshot.gui.misc.DebugMenu):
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
				       qshot.ROOT_EXTERNAL + '/logview/atagar.com__section_devLog.png')
		self.addSeparator()
		qth.makeAction(self, u'ShitMaker ™',
				       lambda: self.signal_command.emit('shitmaker',{}),
				       qicons.icons.heart)
		self.addSeparator()
		qth.makeAction(self, 'Restore Defaults',
				       lambda: self.signal_command.emit('restore_defaults',{}),
				       qicons.actions.undo_grey_16)
		qth.makeAction(self, 'Delete Test Files',
				       lambda: self.signal_command.emit('delete_files',{}),
				       qicons.actions.kill)
		qth.makeAction(self, 'Delete Database Records',
				       lambda: self.signal_command.emit('delete_records',{}),
				       qicons.actions.kill)
		self.addSeparator()
		#qth.makeAction(self, 'Delete Files && Data!', self._deathMurderKill)
		self.addSeparator()
		qth.makeAction(self, 'Show Shell',
				       lambda: self.signal_command.emit('show_shell',{}),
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