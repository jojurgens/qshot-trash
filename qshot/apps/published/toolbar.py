# -*- coding: utf-8-*-

from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.lib.spyder.icon_manager as ima
import qshot.gui.misc

class ToolBar(QtGui.QToolBar):
	signal_command = QtCore.Signal(str)
	def __init__(self, parent):
		super(ToolBar, self).__init__(parent)
		#self.setOrientation(Qt.Horizontal)
##		self.setMouseTracking(True)
		self._addActions()

	def _addActions(self):
		emit = self.signal_command.emit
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
		actions = self._actions = {}

		actions['open_parent'] = \
		    qth.makeAction(self, 'Folder',
		                   lambda: emit('open_parent'),
		                   ima.icon2('fa.folder-open', scale_factor=0.8),
		                   shortcut = 'Ctrl+1',
		                   tooltip = 'Open parent folder')
		self.addSeparator()

		def tooltit(command, text):
			if 'qshot-dev' in __file__:
				return '<b>%s</b><br>%s' % (command, text)
			return text

		actions['integrator_create_file'] = \
		    qth.makeAction(self, 'Create',
		                   lambda: emit('integrator_create_file'),
		                   qicons.qshot.maya_create,
		                   shortcut = 'Ctrl+K',
		                   tooltip = tooltit('integrator_create_file',
		                                     'Create file and add to database'))

		actions['open'] = qth.makeAction(self, 'Launch',
		                                 lambda: emit('integrator_launch_file'),
		                                 qicons.qshot.maya_launch_20b,
		                                 shortcut = 'Ctrl+L',
		                                 tooltip = tooltit('integrator_launch_file',
		                                                   'Open file in new Maya'))

		actions['integrator_open_file'] = \
		    qth.makeAction(self, 'Open',
		                   lambda: emit('integrator_open_file'),
		                   maya_open,
		                   shortcut = 'Ctrl+O',
		                   tooltip = tooltit('integrator_open_file',
		                                     'Open file'))

		actions['integrator_import_file'] = \
		    qth.makeAction(self, 'Import',
		                   lambda: emit('integrator_import_file'),
		                   maya_impr,
		                   shortcut = 'Ctrl+I',
		                   tooltip = tooltit('integrator_create_file',
		                                     'mport file'))

		actions['integrator_reference_file'] = \
		    qth.makeAction(self, 'Reference',
		                   lambda: emit('integrator_reference_file'),
		                   maya_refr,
		                   shortcut = 'Ctrl+R',
		                   tooltip = tooltit('integrator_reference_file',
		                                     'Create reference'))
		self.addSeparator()

		actions['register'] = \
		    qth.makeAction(self, 'Register',
		                   lambda: emit('register_existing_file'),
		                   qicons.actions.database_add,
		                   shortcut = 'Ctrl+D',
		                   tooltip = tooltit('register_existing_file',
		                                     'Add file to database'))

		actions['integrator_save_snapshot'] = \
		    qth.makeAction(self, 'Snapshot',
		                   lambda: emit('integrator_save_snapshot'),
		                   qicons.actions.save_grey,
		                   shortcut = 'Ctrl+S',
		                   tooltip = tooltit('integrator_save_snapshot',
		                                     'Save a snapshot of currently open file'))

		actions['integrator_publish'] = \
		    qth.makeAction(self, 'Publish...',
		                   lambda: emit('integrator_publish'),
		                   qicons.qshot.qpublish16,
		                   shortcut = 'Ctrl+U',
		                   tooltip = tooltit('integrator_publish',
		                                     'Publish currently open file'))
		self.addSeparator()

		actions['integrator_create_thumbnail'] = \
		    qth.makeAction(self, 'New Asset',
		                   self.cmd_create_MOVE_THIS_WHERE_IT_BELONGS,
		                   qicons.actions.new,
		                   shortcut = 'Ctrl+N',
		                   tooltip = tooltit('',
		                                     'Create a new Asset in Qshot'))

		actions['integrator_create_thumbnail'] = \
		    qth.makeAction(self, 'Thumbnail',
		                   lambda: emit('integrator_create_thumbnail'),
		                   qicons.film.camera_negative,
		                   shortcut = 'Ctrl+T',
		                   tooltip = tooltit('integrator_create_thumbnail',
		                                     'Create a screengrab to use as thumbnail'))

		self._spacer = QtGui.QWidget(self)
		self._spacer.setSizePolicy(QtGui.QSizePolicy.Expanding,QtGui.QSizePolicy.Preferred);
		self.addWidget(self._spacer);

		import qshot.apps.qtray.launcher as launcher
		self.launcher = None
		self._qlaunchButton = launcher.qlaunchButton(self)
		self.addWidget(self._qlaunchButton)

		self.orientationChanged.connect(self._onOrientationChanged)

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
		APP = qshot._get_app_from_parent(self)
##		def after_save(records):
##			ids = [r['id'] for r in records]
##			APP = qshot._get_app_from_parent(self)
##			APP.assets_created(records)
##			#self.filelireloadGrid(caller='cmd_create', filters=qshot.NO_VALUE,
##			#                      force_load=ids, select_rows=ids)
		import qshot.gui.create_entities as cr
		gui = cr.show_dialog(self, 'Asset', project=self.parent().APP.project['code'])
		gui.after_save.connect(lambda x: APP.assets_created(x))
		self.createEntity = []
		self.createEntity.append(gui)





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