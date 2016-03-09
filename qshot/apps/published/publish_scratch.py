import sys
MAYA = 'maya' in sys.executable
from qshot import Path
from qshot.qt import QtGui,QtCore,Qt

def APP_execute_command(self, operation, args, __superclass_hack):
##		if operation in self._commands._commands:
##			if operation in ('integrator_open_file', 'integrator_create_file'):
##				raise RuntimeError(operation)
##			else:
		#self._commands._execute_command(operation, self.context.filepath, self.context)

	if operation in ('integrator_launch_file',):
		# Show the busyCursor briefly, to indicate to the user that stuff is happening
		self.window.setCursor(Qt.BusyCursor)
		QtGui.QApplication.processEvents()
		QtCore.QTimer.singleShot(2000, lambda: self.window.setCursor(Qt.ArrowCursor))

	if args and 'entities' in args:
		assert args['entities'][0]['code'] == self.context.filepath

	if operation=='integrator_create_thumbnail':
		screenGrab(self, args['entities'])

	elif operation=='open_parent':
		# todo: support multi selection
		path = Path(self.context.filepath).parent
		if not path.exists():
			if self.show_question(('Folder does not exist: %s'
		                           '\nDo you want to create it?') % path):
				path.mkdir()
			else:
				return
		path.startfile()

	elif operation in ('integrator_open_file', 'integrator_import_file',
	                   'integrator_reference_file', 'integrator_launch_file',
	                   'integrator_create_file', 'register_existing_file'):
		self._commands._execute_command(operation, self.context.filepath, self.context)


	elif operation == 'register_existing_file':
		self._commands.register_file('', self.context, 'register_existing_file')


	elif operation=='delete_files':
		self._death_murder_kill(files=True)

	elif operation=='delete_records':
		self._death_murder_kill(records=True)

	elif operation=='restore_defaults':
		self.window.restoreDefaults()

	elif operation=='add_widget_tooltips':
		self.window.addWidgetToolTips()

	elif operation=='subTabs_lazyWidgetBuilt':
		# @8474874 goddamm laziness: Connect signals later
		self.window._onSubtabBuilt(**args)

	elif hasattr(self, operation):
		func = getattr(self, operation)
		func(**args)

	else:
		__superclass_hack.execute_command(self, operation, args)
##		#self.engine.execute_command(operation, args, self)
##		try:
##			self.engine.execute_command(operation, args, self)
##		except UserWarning as err:
##			self.show_messagebox('warn', unicode(err))
##		except Exception as err:
##			self.show_traceback(err)
##			self.raise_exception(err)

def screenGrab(APP, entities):
	if MAYA:
		import qshot.programs.maya.gui as mayagui

	def onGrabbedImage(dlg, filepath):
		print 'GRABBED', filepath
		#APP.window.show()
		dlg.raise_()
		APP.app_widgets['screen_grab'].show()

	def onStartGrab():
		if MAYA:
			mayagui.toggleWindows(True, True)
		APP.window.hide()
		QtGui.QApplication.processEvents()

	def saveImage(images):
		if MAYA:
			mayagui.toggleWindows(False, True)
		APP.window.show()
		grab.hide()
		QtGui.QApplication.processEvents()
		import qshot.thumbnail.create_thumbnail as cr_thumb
		cr_thumb.create(entities[0], source=images[-1])
		APP._something_happened('integrator_create_thumbnail',
				                {'filepath':images[-1],
				                 'context':None,
				                 'entity': entities[0]})

	if 'screen_grabX' not in APP.app_widgets:
		import qshot.qt.tank.screen_grab as screen_grab
		grab = screen_grab.ScreenGrabDialog(APP.window, restrict_16_9=True)
		grab._gui.screenGrabButton.grabbedImage.connect(lambda x:onGrabbedImage(grab, x))
		grab._gui.screenGrabButton.startGrab.connect(onStartGrab)
		grab.grabbedImages.connect(saveImage)
		grab.rejected.connect(APP.window.show)
		#APP.window.leftLayout.addWidget(grab)
		APP.app_widgets['screen_grab'] = grab

	APP.app_widgets['screen_grab'].capture()