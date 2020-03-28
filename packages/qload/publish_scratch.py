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
                          screengrab_path='', creating_snapshot=True):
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
	else:
		thumbnail = _DEFAULT_THUMBNAIL
		projectfile._thumbnail = str(thumbnail)

	# Create an initial default snapshot of the workfile, using the funky new system
	import qsnap as snapshot
	snap = snapshot.SnapShot(filepath,
	                         dialog=False,
	                         thumbnail_data = thumbnail,
	                         projectfile = projectfile,
	                         message = message,
	                         metadata = {'context': context})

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


if __name__=='__main__':
	from qshot.core import Context
	context = Context(['Project', u'elias', 1001],
		              ['Asset', u'big_blinky', 6632], [], [],
		              'look', 'N:/elias/asset/char/big_blinky/look/dev/big_blinky_look.ma')
	register_snapshot('N:/elias/asset/char/big_blinky/look/dev/big_blinky_look.ma',
		              'big_blinky_look_29292.292.zip',
		              context, '', 'Hello you person')

##from  qshot.qt import QtGui, QtCore, Qt
##import qshot.thumbnail
##import qshot.qgrid2.formatters
##import qshot.icons2 as qicons

##def PAINT_DELEGATAROONI(self, painter, option, index):
##	option.state &= ~QtGui.QStyle.State_HasFocus # Avoid selection border
##
##	m = index.model()
##	column = index.column()
##	rowId = self.parent().model().data(index, Qt.UserRole)
##	data = self.parent()._rows[rowId]
##	doc = QtGui.QTextDocument(self)
##	doc.setDefaultFont(option.font)
##
##	message = data['message']
##	if message=='Publish':
##		icon = 'qload/qpublish'
##	elif message.startswith('Publish:'):
##		message = message.replace('Publish:', '')
##		icon = 'qload/qpublish'
##	elif message=='Registered existing file' or message.startswith('Save as of'):
##		icon = 'qload/database_add'
##	else:
##		icon = 'qload/save_grey'
##	#<img src=":/icons/transparent.png">
##
##	html = """
##	<img src=":/{icon}">  {message}<br>
##	 <font color=#A9A9A9><b>{created_by_str}</b>, {created_at_pretty}</font><br>
##
##	""".format(icon = icon,
##	           message = data['message'],
##	           created_at_pretty = qshot.qgrid2.formatters.prettyDate('created_at', data['created_at']),
##	           created_by_str = data['created_by_str'].capitalize())
##	doc.setHtml(html)
##	#({created_at})
##
##
##	ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
##	leftPoint = QtCore.QPoint(option.rect.x(),  option.rect.y()+1)
##	#painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
##	painter.setClipRect(option.rect)
##	doc.setTextWidth(option.rect.width())
##	painter.translate(leftPoint)
##
##	doc.documentLayout().draw(painter, ctx)
##
##	#	return super(QCustomDelegate, self).paint(painter, option, index)
##	return
##	rect = option.rect
##
##	x, y = rect.x(), rect.y()
##	if column == 0:
##		pass
##		#data = m.data(index, QtCore.Qt.EditRole)
##	elif column == 1:
##		#key = index.model().data(index, QtCore.Qt.EditRole)
##		#if qshot.qt._PYSIDE:
##		#	# PySide/PyQt incmpatibility - tuple is cast to list
##		#	key = tuple(key)
##		#
##		#if key in ('Favorites','Recent','References','Sequences'):
##		#	#painter.drawText(x+5, y+10, key)
##		#	return
##		## QLOAD_SHOTS
##		if key in self.parent().lazyAssModelHack:
##			data = self.parent().lazyAssModelHack[key]
##			# Set status icon on each asset representing the status each asset has.
##			# Todo: Maybe support showing task/step specific icons
##			if key[0] == 'Asset':
##				status_icon = None
##				if data['status']:
##					status_icon = self.status_icons.get(data['status'].lower())
##				if not status_icon:
##					status_icon = self.status_icons['wtg']
##
##				painter.drawPixmap(x, y, status_icon)      # asset icon
##				painter.drawText(x+20, y+12, data['code']) # text
##			elif key[0] == 'Shot':
##				painter.drawPixmap(x+12, y, qicons.shotgun.Shot.QPixmap)
##				painter.drawText(x+27, y+10, data['code'])
##			elif key[0] == 'Sequence':
##				painter.drawText(x+23, y+10, data['code'])
##			else:
##				try:
##					pixmap = data['step_icon'].QPixmap
##				except:
##					data['step_icon'].QPixmap
##
##				# paint the step icon
##				painter.drawPixmap(x+16, y, pixmap)
##
##				# paint the step text
##				painter.drawText(x+34, y+10, data['step'])
##
##				# paint the status icon (to the right)
##				offset = 100
##				if data['status_icon']:
##					painter.drawPixmap(x+offset, y, data['status_icon'].QPixmap)