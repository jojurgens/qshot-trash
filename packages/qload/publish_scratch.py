from __future__ import division, print_function as _print_function
import os, sys
from copy import deepcopy
from qpath import Path
from qshot import STORAGE
from qshot.qt import QtGui,QtCore,Qt

import qshot.api._base as api_base
import qshot.api.publish as api_publish
import qshot.thumbnail as thumb
from qload.constants import HOOKS
from qload import constants as c

import qshot.loggers2 as _loggers
LOG = _loggers.getLogger(__name__)

_DEFAULT_THUMBNAIL = {'thumbnail_date': '2016-04-26 17:12:24',
                      'thumbnail_fit': '16:9',
                      'thumbnail_origin': 'bofaa_boffa.png',
                      'thumbnail_path': STORAGE + '/animando/misc/placeholders/maya_default_thumbnail_16.9.jpg',
                      'thumbnail_sizes': [(320, 180)],
                      'thumbnail_source': STORAGE + '/animando/misc/placeholders/maya_default_thumbnail_1680.png',
                      'thumbnail_source_date': '2016-04-26 17:12:19',
                      'thumbnail_source_dimensions': (1679, 944),
                      'thumbnail_source_filesize': 126.8}
_DEFAULT_THUMBNAIL['thumbnail'] = dict((k.replace('thumbnail_',''),v)
                                       for k,v in _DEFAULT_THUMBNAIL.items())
_DEFAULT_THUMBNAIL['filmstrip'] = {}

MISSING_FILES_THUMBNAIL = deepcopy(_DEFAULT_THUMBNAIL)
MISSING_FILES_THUMBNAIL['thumbnail'].update(
    {'imageHeight': 135,
     'path': STORAGE + '/animando/misc/placeholders/x.png',
     'sizes': [64, 128, 240, 320, 512, 720]})

def APP_execute_command(self, operation, args, __superclass_hack):
	LOG.info("APP_execute_command '%s', %s" % (operation, args))
	if operation not in (HOOKS.create_thumbnail, 'copy_path', 'open_parent',):
		self._log.debug("'%s', %s" % (operation, args))

	if operation in (HOOKS.launch_file,):
		# Show the busyCursor briefly, to indicate to the user that stuff is happening
		self.window.setCursor(Qt.BusyCursor)
		QtGui.QApplication.processEvents()
		QtCore.QTimer.singleShot(2000, lambda: self.window.setCursor(Qt.ArrowCursor))

	if args.get('entities'):
		if args['entities'][0]['full_path'] != self.context.filepath:
			self._log.warn('WRONG PATH OR EMPTY CONTEXT')

	if operation==HOOKS.create_thumbnail:
		self._log.debug("'%s', %s" % (operation, args))
		screenGrab(self, args['entities'])

	elif operation=='copy_path':
		self._log.info("'%s', %s" % (operation, args))
		# todo: support multi selection

		if args['what']=='parent':
			path = Path(self.context.filepath).parent
		else:
			path = Path(self.context.filepath)
		path = path.bslash if os.name=='nt' else path.fslash
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(path)

	elif operation=='open_parent':
		self._log.info("'%s', %s" % (operation, args))
		# todo: support multi selection
		path = Path(self.context.filepath).parent
		if not path.exists():
			if self.gui.show_question(('Folder does not exist: %s'
			                           '\nDo you want to create it?') % path):
				path.mkdir()
			else:
				return
		path.startfile()

	elif operation in (HOOKS.open_file, HOOKS.import_file,
		               HOOKS.reference_file, HOOKS.launch_file,
		               HOOKS.create_file, HOOKS.register_existing_file):
		self._commands._execute_command(operation, self.context.filepath, self.context)

	elif operation == HOOKS.register_existing_file:
		self._commands.register_file('', self.context, HOOKS.register_existing_file)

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

def screenGrab(appi, entities):
	LOG.info('Create screengrab')
	if not entities:
		appi.gui.show_error('Nothing selected')
		return
	elif not entities[0]['id']:
		appi.gui.show_warning("Cannot add thumbnail to a file that hasn't"
		                      " been registered in the database.\n"
		                      "Please right click the project file and do that.")
		return

	if c.MAYA:
		import qshot.programs.maya.gui as mayagui

	def onGrabbedImage(dlg, filepath):
		dlg.raise_()
		dlg.show()

	def onStartGrab():
		if c.MAYA:
			mayagui.toggleWindows(True, True)
		appi.window.hide()
		QtGui.QApplication.processEvents()

	def saveImage(entities, images):
		if c.MAYA:
			mayagui.toggleWindows(False, True)
		appi.window.show()
		dlg.hide()
		QtGui.QApplication.processEvents()
		import qshot.thumbnail.create_thumbnail as cr_thumb
		cr_thumb.create(entities[0], source=images[-1])
		appi._something_happened(HOOKS.create_thumbnail,
				                 {'filepath':images[-1],
				                  'context':None,
				                  'entity': entities[0]})

	if 1:
		import qshot.qt.tank.screen_grab as screen_grab
		dlg = screen_grab.ScreenGrabDialog(appi.window, aspectRatio='16:9')
		dlg._gui.screenGrabButton.grabbedImage.connect(lambda x:onGrabbedImage(dlg, x))
		dlg._gui.screenGrabButton.startGrab.connect(onStartGrab)
		dlg.grabbedImages.connect(lambda img: saveImage(entities, img))
		dlg.rejected.connect(appi.window.show)

		#dlg.capture()
		from qsnap.screengrab import screengrab
		image = screengrab()

		# Cheap hacking of the Shotgun screengrab thing. This whole
		# screengrab/snapshot dialog system has several versions of similar
		# classes piled on top of each other, so a rewrite is needed. Now we'll
		# just dig deep into the innards of this thing to make it work.
		dlg._images.append(image)
		dlg._gui.screenGrabButton.setImage(QtGui.QPixmap(image))
		dlg.show()


def register_new_workfile(filepath, context, operation, message='',
                          screengrab_path='', create_snapshot=True):
	LOG.info("register_new_workfile: '%s' '%s'" % (filepath, context))
	message = message.strip()
	if operation==HOOKS.register_default_file:
		message = message or 'Default file created by Qshot Loader'
	elif operation==HOOKS.register_existing_file:
		message = message or 'Registered existing file'
	elif operation=='SaveShitBang':
		pass
	else:
		raise qshot.exc.ArgumentError('Unknown operation: %s' % operation)

	projectfile = api_publish.register_workfile(entity_type = context.entity_type,
	                                            project = context.project,
	                                            entity = context.entity,
	                                            category = 'workfile',
	                                            step = context.step,
	                                            workfile = filepath)

	if screengrab_path:
		# thumbnail will be done in QThread eventually
		from qsnap._debug import GlobalTimer
		thumbnail = thumb.create_workfile_thumbnail(entity = projectfile,
		                                            projectname = context.project.code,
		                                            entity_type = 'ProjectFile',
		                                            source = screengrab_path,
		                                            save_to_database = True,
		                                            TIMER = GlobalTimer('thumbnail'))
	elif not projectfile._thumbnail:
		projectfile._thumbnail = str(_DEFAULT_THUMBNAIL)
		projectfile.commit()

	# Create an initial default snapshot of the workfile, using the funky new system
	if create_snapshot:
		import qsnap as snapshot
		snap = snapshot.SnapShot(filepath,
								 dialog=False,
								 thumbnail_data = thumbnail,
								 projectfile = projectfile,
								 message = message,
								 metadata = {'context': context})
	else:
		snap = None

	return projectfile, snap


def register_snapshot(filepath, snapshot_file, context, message='', thumbnail=None):
	LOG.info("register_snapshot: '%s' '%s'" % (filepath, context))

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

	if thumbnail:
		# thumbnail will be done in QThread eventually
		create_thumbnail(pub_record, workfile, context, thumbnail)

	return pub_record

def snap(step='', **kwargs):
	# This is supposed to be deprecated, but getting a bizarro bug, so keep it for now
	LOG.debug('call qsnap.screengrab')
	import qsnap.screengrab as screengrab
	return screengrab.screengrab(step=step, **kwargs)


##if __name__=='__main__':
##	from qshot.core import Context
##	context = Context(['Project', u'elias', 1001],
##		              ['Asset', u'big_blinky', 6632], [], [],
##		              'look', 'N:/elias/asset/char/big_blinky/look/dev/big_blinky_look.ma')
##	register_snapshot('N:/elias/asset/char/big_blinky/look/dev/big_blinky_look.ma',
##		              'big_blinky_look_29292.292.zip',
##		              context, '', 'Hello you person')



##def _sabelSnapshotFailureFix(workdir, step):
##	# From September to December on Sabel, publishevents weren't registered
##	# on shots, so need to look for them in the actual snapshot folder
##	import datetime as dt
##	from qshot.lib.qpath.fastwalk import fastwalk
##	snaps = []
##	snapshots_root = Path(workdir+'/_snapshots')
##	if not snapshots_root.exists():
##		return
##	for filedir in Path(workdir+'/_snapshots').dirs():
##		if filedir.ext2 in ('ma', 'mb'):
##			snapdirs = [x for x in filedir.dirs() if '.mb' in x or '.ma' in x]
##			for snapdir in snapdirs:
##				snapfiles = snapdir.files()
##				mayafile = [x for x in snapfiles if x.endswith('.ma') or x.endswith('.mb')]
##				if mayafile:
##					mayafile = mayafile[0]
##					date = mayafile.modified().datetime# dt.datetime.strptime(mayafile, '%Y-%m-%d_%H.%M.%S')
##					if date < dt.datetime(2018, 9, 14):
##						continue
##					link_name = mayafile.name.split('_')[0]
##				else:
##					mayafile = None
##					date = None
##					link_name = filedir.name
##
##				snaps.append({#.strftime('%Y-%m-%d_%H.%M.%S')] = {
##					'code': '{0}/{1}'.format(*snapdir.splitall()[-2:]),
##					'source_name':  filedir.name,
##					'snapdir': str(snapdir),
##					'created_at': date,
##					'step': step,
##					'link_name': link_name,
##					'screengrab': any(['screengrab' in f for f in snapfiles]),
##					'json': any(['json' in f for f in snapfiles]),
##					'yaml': any(['yaml' in f for f in snapfiles])
##					})
##			snaps.append(snaps)
##	return snaps
##
##def sabelFix():
##	seqs = [u'q001.0', u'q002.0', u'q005.0', u'q006.0', u'q007.0', u'q008.0', u'q009.0', u'q010.0', u'q011.0', u'q011.5', u'q012.0', u'q013.0', u'q014.0', u'q016.0', u'q017.0', u'q018.0', u'q019.0', u'q021.0', u'q022.0', u'q023.0', u'q024.0', u'q025.0', u'q026.0', u'q027.0', u'q028.0', u'q029.0', u'q030.0', u'q031.0', u'q033.0', u'q034.0', u'q035.0', u'q036.0', u'q038.0', u'q039.0', u'q041.0', u'q042.0', u'q043.0', u'q044.0', u'q045.0', u'q045.5', u'q046.0', u'q047.0', u'q048.0', u'q049.0', u'q050.0', u'q051.0', u'q052.0', u'q053.0', u'q054.0', u'q055.0', u'q056.0', u'q058.0', u'q059.0', u'q060.0', u'q061.0', u'q062.0', u'q063.0', u'q064.0', u'q065.0', u'q066.0', u'q067.0', u'q068.0', u'q069.0', u'q070.0', u'q071.0', u'q072.0', u'q073.0', u'q075.0', u'q076.0', u'q078.0', u'q079.0', u'q080.0', u'q085.0', u'q088.0', u'q089.0', u'q090.0', u'q092.0', u'q093.0', u'q094.0', u'q095.0', u'q096.0', u'q098.0', u'q099.0', u'q100.0', u'q102.0', u'q103.0', u'q104.0', u'q105.0', u'q107.0', u'q108.0', u'q115.0', u'q116.0', u'q118.0', u'q119.0', u'q120.0', u'q121.0', u'q122.0', u'q125.0', u'q126.0', u'q127.0', u'q128.0', u'q129.0', u'q133.0', u'q133.5', u'q134.0', u'q135.0', u'q136.0', u'q137.0', u'q138.0', u'q139.0', u'q139.5', u'q140.0', u'q141.0', u'q142.0', u'q143.0', u'q144.0', u'q146.0', u'q149.0', u'q151.0', u'q151.9', u'q153.0', u'q154.0', u'q155.0', u'q156.0', u'q157.0', u'q158.0', u'q159.0', u'q160.0', u'q200.0', u'q501.0', u'q502.0', u'q502.2', u'q502.4', u'q502.6', u'q502.8', u'q502.9', u'q503.0', u'q504.0', u'q666.0', u'q901.0', u'q910.0', u'q911.0', u'q912.0', u'q920', u'q920.0', u'q921', u'q921.0', u'q922.0', u'q999.9']
##	for seq in seqs:
##		for step in ('light', 'anim'):
##			if 1:
##				seqdir = Path(r'N:\sabeltann\footage\{seq}\{step}'.format(**locals()))
##				cachefile = Path(r'S:\pipeline\resources\qload\{seq}-{step}.pickle'.format(**locals()))
##				if not seqdir.exists():
##					continue
##				if cachefile.exists():
##					continue
##
##				snaps = _sabelSnapshotFailureFix(seqdir, step)
##				if not snaps:
##					continue
##				cachefile.write(snaps, pickle=True)
##				x = cachefile.read(pickle=True)
##				print(cachefile)
##			#except Exception as err:
##			#	print(err)
##
##if __name__=='__main__':
##	sabelFix()