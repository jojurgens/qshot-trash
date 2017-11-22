import sys
from copy import deepcopy
from qshot import Path
from qshot.qt import QtGui,QtCore,Qt

import qshot.api._base as api_base
import qshot.api.publish as api_publish
import qshot.thumbnail_party as thumb

MAYA = 'maya' in sys.executable

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
LOG = _loggers.register_logger(_LOGNAME)

_DEFAULT_THUMBNAIL = {'thumbnail_date': '2016-04-26 17:12:24',
                      'thumbnail_fit': '16:9',
                      'thumbnail_origin': 'bofaa_boffa.png',
                      'thumbnail_path': 'S:/pipeline/qshot_storage2/animando/misc/placeholders/maya_default_thumbnail_16.9.jpg',
                      'thumbnail_sizes': [(320, 180)],
                      'thumbnail_source': 'S:/pipeline/qshot_storage2/animando/misc/placeholders/maya_default_thumbnail_1680.png',
                      'thumbnail_source_date': '2016-04-26 17:12:19',
                      'thumbnail_source_dimensions': (1679, 944),
                      'thumbnail_source_filesize': 126.8}
_DEFAULT_THUMBNAIL['thumbnail'] = dict((k.replace('thumbnail_',''),v)
                                       for k,v in _DEFAULT_THUMBNAIL.items())
_DEFAULT_THUMBNAIL['filmstrip'] = {}

MISSING_FILES_THUMBNAIL = deepcopy(_DEFAULT_THUMBNAIL)
MISSING_FILES_THUMBNAIL['thumbnail'].update(
    {'imageHeight': 135,
     'path': 'S:/pipeline/qshot_storage2/animando/misc/placeholders/x.png',
     'sizes': [64, 128, 240, 320, 512, 720]})

def APP_execute_command(self, operation, args, __superclass_hack):
	print "APP_execute_command '%s', %s" % (operation, args)
	self._log.debug("APP_execute_command '%s', %s" % (operation, args))
##		if operation in self._commands._commands:
##			if operation in ('integrator_open_file', 'integrator_create_file'):
##				raise RuntimeError(operation)
		#self._commands._execute_command(operation, self.context.filepath, self.context)

	if operation in ('integrator_launch_file',):
		# Show the busyCursor briefly, to indicate to the user that stuff is happening
		self.window.setCursor(Qt.BusyCursor)
		QtGui.QApplication.processEvents()
		QtCore.QTimer.singleShot(2000, lambda: self.window.setCursor(Qt.ArrowCursor))

	if args.get('entities'):
		if args['entities'][0]['full_path'] != self.context.filepath:
			print 'WRONG PATH OR EMPTY CONTEXT'

	if operation=='integrator_create_thumbnail':
		screenGrab(self, args['entities'])

	elif operation=='copy_path':
		# todo: support multi selection
		if args['what']=='parent':
			path = Path(self.context.filepath).parent.slash()
		else:
			path = Path(self.context.filepath).slash()
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(path)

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

	elif operation=='reload_app':
		self._reload_app()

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

def screenGrab(appi, entities):
	if MAYA:
		import qshot.programs.maya.gui as mayagui

	def onGrabbedImage(dlg, filepath):
		print 'GRABBED', filepath
		#appi.window.show()
		dlg.raise_()
		dlg.show()

	def onStartGrab():
		if MAYA:
			mayagui.toggleWindows(True, True)
		appi.window.hide()
		QtGui.QApplication.processEvents()

	def saveImage(entities, images):
		if MAYA:
			mayagui.toggleWindows(False, True)
		appi.window.show()
		dlg.hide()
		QtGui.QApplication.processEvents()
		import qshot.thumbnail.create_thumbnail as cr_thumb
		cr_thumb.create(entities[0], source=images[-1])
		appi._something_happened('integrator_create_thumbnail',
				                 {'filepath':images[-1],
				                  'context':None,
				                  'entity': entities[0]})

##	if 'screen_grabX' not in appi.app_widgets:
	if 1:
		import qshot.qt.tank.screen_grab as screen_grab
		dlg = screen_grab.ScreenGrabDialog(appi.window, restrict_16_9=True)
		dlg._gui.screenGrabButton.grabbedImage.connect(lambda x:onGrabbedImage(dlg, x))
		dlg._gui.screenGrabButton.startGrab.connect(onStartGrab)
		dlg.grabbedImages.connect(lambda img: saveImage(entities, img))
		dlg.rejected.connect(appi.window.show)
		#appi.window.leftLayout.addWidget(dlg)
##		appi.app_widgets['screen_grab'] = dlg

		#dlg.capture()
		from qshot.apps.snapshot.screengrab import screengrab
		image = screengrab()

		# Cheap hacking of the Shotgun screengrab thing. This whole
		# screengrab/snapshot dialog system has several versions of similar
		# classes piled on top of each other, so a rewrite is needed. Now we'll
		# just dig deep into the innards of this thing to make it work.
		dlg._images.append(image)
		dlg._gui.screenGrabButton.setImage(QtGui.QPixmap(image))
		dlg.show()
		#dlg.grabbedImages.emit(dlg._images)


def register_new_workfile(filepath, context, operation, message='',
                          screengrab_path='', creating_snapshot=True):
	LOG.debug("register_new_workfile: '%s' '%s'" % (filepath, context))
	message = message.strip()
	if operation=='register_default_file':
		message = message or 'Default file created by Qshot Loader'
	elif operation=='register_existing_file':
		message = message or 'Registered existing file'
	elif operation=='SaveShitBang':
		pass
	else:
		raise qshot.ArgumentError('Unknown operation: %s' % operation)

	wf_record = api_publish.register_workfile(entity_type = context.entity_type,
		                                      project = context.project,
		                                      entity = context.entity,
		                                      category = 'workfile',
		                                      step = context.step,
		                                      workfile = filepath)

	if screengrab_path:
		# thumbnail will be done in QThread eventually
		thumbnail = thumb.create_workfile_thumbnail(entity = wf_record,
		                                            projectname = context.project.code,
		                                            entity_type = 'ProjectFile',
		                                            source = screengrab_path,
		                                            save_to_database = True)
	else:
		thumbnail = _DEFAULT_THUMBNAIL
		wf_record._thumbnail = str(thumbnail)

	# Create an initial default snapshot of the workfile, using the funky new system
	import qshot.apps.snapshot as snapshot
	snap = snapshot.SnapShot(filepath,
	                         dialog=False,
	                         thumbnail_data = thumbnail,
	                         workfile = wf_record,
	                         message = message)

	return wf_record, snap


def register_snapshot(filepath, snapshot_file, context, message='', thumbnail=None):
	LOG.debug("register_new_workfile: '%s' '%s'" % (filepath, context))

	workfile = api_base.resolve_one('ProjectFile', filepath,
		                            project=context.project)

	pub_record = api_publish.register_publish(workfile,
		                                      snapshot_file = snapshot_file,
		                                      release_files = None,
		                                      public_files = None,
		                                      #name = '{step}-{i:>03d}'.format(code=code, step=step,i=i+1),
		                                      message = message)
	LOG.debug("register_snapshot done: workfile: %s, %s, publish=%s" \
		      % (filepath, snapshot_file, pub_record))
	#self.loadFileList([self.currentEntity]) # reload


	if thumbnail:
		# thumbnail will be done in QThread eventually
		create_thumbnail(pub_record, workfile, context, thumbnail)

	return pub_record



##def create_thumbnail(publish_record, workfile, context, thumbnail):
##	thumbnail = thumb.create_workfile_thumbnail(entity = publish_record,
##		                                        projectname = context.project.code,
##		                                        entity_type = 'PublishEvent',
##		                                        source = thumbnail,
##		                                        save_to_database = True)
##
##	# the thumbnail is created for the api_publishEvent recod. In order to always
##	# show the latest thumbnail on the WorkFile, just copy the data from
##	# api_publish to WorkFile
##	workfile._thumbnail = publish_record._thumbnail
##	workfile.commit()
##	return thumbnail


def launch_maya(filepath, context):
	# Cheap hack - we will need a default Maya bat file, use Kutoppen for now
	startfile = r"N:\kutoppen\maya2018_kutoppen_current.bat"
	if 'elias' in filepath:
		if MAYA:
			import apps.maya
			if 'qscripts_beta' in str(apps.maya):
				startfile = r"N:\elias\maya2016_elias_beta.bat"
			else:
				startfile = r"N:\elias\maya2016_elias.bat"
		else:
			startfile = r"N:\elias\maya2016_elias.bat"
	elif 'qshot_test_project' in filepath:
		startfile = r'S:\pipeline\test_projects\qshot_test_project\maya2018_qshot_test_project_dev.bat'

	# todo: Start with correct environment
	import subprocess
	subprocess.Popen('%s %s' % (startfile, filepath))
	return ('%s %s' % (startfile, filepath))



def snap(step='', **kwargs):
	import qshot.apps.snapshot.screengrab as screengrab
	return screengrab.screengrab(step=step, **kwargs)
##	import qshot.programs.maya.commands as qcm
##	import qshot.programs.maya.capture as capture
##	# If this is an animation scene, we may be able to figure out which camera
##	# to use for snapshot
##	#try:
##	camera = ''
##	shots = qcm.getCurrentShots()
##	if shots:
##		camera = shots[0].currentCamera
##		if camera:
##			camera = camera.get().name()
##
##	snop = capture.snap(camera=camera,
##	                    compression='jpg',
##	                    off_screen=True,
##	                    width=999,
##	                    height=999,
##	                    camera_options=None,
##	                    display_options = {'displayGradient': False,
##	                                       'background': (0.36,0.36,0.36)},
##	                    viewport_options={'wireframeOnShaded':True,
##	                                      'headsUpDisplay': False,
##	                                      'imagePlane': False,
##	                                      'nurbsSurfaces': True,
##	                                      'nurbsCurves': step=='rig',
##	                                      'locators': step=='rig',
##	                                      'ikHandles': step=='rig',
##	                                      'joints': step=='rig'},
##	                    viewport2_options=None,
##	                    **kwargs)
##	return snop



if __name__=='__main__':
	from qshot.core import Context
	context = Context(['Project', u'elias', 1001],
		              ['Asset', u'big_blinky', 6632], [], [],
		              'look', 'N:/elias/asset/char/big_blinky/look/dev/big_blinky_look.ma')
	register_snapshot('N:/elias/asset/char/big_blinky/look/dev/big_blinky_look.ma',
		              'big_blinky_look_29292.292.zip',
		              context, '', 'Hello you person')
