from __future__ import division, print_function as _print_function

import os
from copy import deepcopy

import qshot
import qshot.api._base as api_base
import qshot.api.publish as api_publish
import qshot.thumbnail as thumb
from qshot import Path
from qshot import loggers
from qshot.qt import QtGui, QtCore, Qt
from .. import constants as c
from .. import settings

LOG = loggers.getLogger(__name__)

def screenGrab(appi, entities):
	LOG.info('Create screengrab')
	if not entities:
		appi.window.showError('Nothing selected')
		return
	elif not entities[0]['id']:
		appi.window.showWarning("Cannot add thumbnail to a file that hasn't"
								" been registered in the database.\n"
								"Please right click the project file and do that.")
		return

	def onGrabbedImage(dlg, filepath):
		dlg.raise_()
		dlg.show()

	def onStartGrab():
		appi.window.hide()
		QtGui.QApplication.processEvents()

	def saveImage(entities, images):
		appi.window.show()
		dlg.hide()
		QtGui.QApplication.processEvents()
		import qshot.thumbnail.create_thumbnail as cr_thumb
		cr_thumb.create(entities[0], source=images[-1])
		appi._something_happened(c.CREATE_THUMBNAIL,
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


def register_new_workfile(filepath, variation, operation, message='',
                          screengrab_path='', create_snapshot=True):
	LOG.info("register_new_workfile: '%s' '%s'" % (filepath, variation))
	message = message.strip()
	if operation==c.REGISTER_DEFAULT_FILE:
		message = message or 'Default file created by Qshot Loader'
	elif operation==c.REGISTER_EXISTING_FILE:
		message = message or 'Registered existing file'
	elif operation=='SaveShitBang':
		pass
	else:
		raise qshot.exc.ArgumentError('Unknown operation: %s' % operation)

	from qshot.sql.helpers import replace_sessions
	replace_sessions()
	projectfile = api_publish.register_workfile(
	    entity_type = 'Asset',
	    project = variation.project,
	    entity = variation.entity,
	    category = 'workfile',
	    step = variation.step,
	    workfile = filepath
	)

	if screengrab_path:
		# thumbnail will be done in QThread eventually
		from qsnap._debug import GlobalTimer
		thumbnail = thumb.create_workfile_thumbnail(
		    entity = projectfile,
		    projectname = variation.project.code,
		    entity_type = 'ProjectFile',
		    source = screengrab_path,
		    save_to_database = True,
		    TIMER = GlobalTimer('thumbnail')
		)
	elif not projectfile._thumbnail:
		projectfile.set_thumbnail(c._DEFAULT_THUMBNAIL)
		projectfile.commit()

	# Create an initial default snapshot of the workfile, using the funky new system
	if create_snapshot:
		import qsnap as snapshot
		snap = snapshot.SnapShot(
		    filepath,
		    dialog=False,
		    #thumbnail_data = thumbnail,
		    projectfile = projectfile,
		    message = message,
		    metadata = {'variation': variation._safe_data()}
		)
		snap.thumbnail = projectfile.thumbnail
	else:
		snap = None

	return projectfile, snap


def register_snapshot(filepath, snapshot_file, variation, message='', thumbnail=None):
	LOG.info("register_snapshot: '%s' '%s'" % (filepath, variation))

	workfile = api_base.resolve_one('ProjectFile', filepath,
		                            project=variation.project)

	pub_record = api_publish.register_publish(
	    workfile,
	    snapshot_file = snapshot_file,
	    release_files = None,
	    public_files = None,
	    #name = '{step}-{i:>03d}'.format(code=code, step=step,i=i+1),
	    message = message
	)
	LOG.debug("register_snapshot done: workfile: %s, %s, publish=%s" \
		      % (filepath, snapshot_file, pub_record))

	if thumbnail:
		# thumbnail will be done in QThread eventually
		create_thumbnail(pub_record, workfile, variation, thumbnail)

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
