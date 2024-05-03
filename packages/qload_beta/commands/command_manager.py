from __future__ import division, print_function
from qshot.qsix import basestring
import six
import sys

import qshot
import qshot.core
import qshot.core.support
import qshot.icons2 as qicons
from qshot import Path
from qshot import loggers
from qshot.qt import QtCore#, QtGui
from qshot.qt import qtawesome

from .. import constants as c
from .. import lib
from ..datatypes import AssetVariant

if qshot.TYPE_CHECKING:
	from qshot.qt.QtGui import QWidget
	from ..application import QloadApp, QloadGuiApp2

if c.MAYA:
	import maya.cmds as mc # type: ignore
	import maya.mel as mel # type: ignore
	from qscripts.apps.maya import qload_commands as qcm # type: ignore
elif qshot.EXECUTABLE == 'nuke':
	import nuke # type: ignore

FILE_NOT_REGISTERED = 'FILE_NOT_REGISTERED'
SNAPSHOT_SAVE_FIRST = True
ZIP_SUBPROCESS = True

def _tooltip(command, text):
	if qshot.DEBUGMODE:
		return '<b>%s</b><br>%s <font color=grey># 83471</font>' % (command, text)
	return text


_ACTIONS = {

    c.LAUNCH_FILE:          {'label': 'Launch',
                             'icon': qicons.qshot.maya_launch_20,
                             'shortcut': 'Ctrl+L',
                             'tooltip': _tooltip(c.LAUNCH_FILE,
                                                "Open file in new Maya, using the"
                                                " studio environment setting for"
                                                " parent project")},

    c.CREATE_FILE:          {'label': 'Create Files && Folders',
                             'icon': qicons.qshot.maya_create,
                             'shortcut': 'Ctrl+K',
                             'tooltip': _tooltip(c.CREATE_FILE,
                                                 'Create file and add to database')},

    c.CREATE_VARIATION:     {'label': 'Create Variant',
                             'icon': qicons.qshot.maya_create,
                             #'shortcut': 'Ctrl+K',
                             'tooltip': _tooltip(c.CREATE_FILE,
                                                 'Create a new variant for current asset')},

    c.OPEN_FILE:            {'label': 'Open',
                             'icon': qicons.qshot.maya3_open,
                             'shortcut': 'Ctrl+O',
                             'tooltip': _tooltip(c.OPEN_FILE, 'Open file')},

    c.IMPORT_FILE:          {'label': 'Import',
                             'icon': qicons.qshot.maya3_import,
                             'shortcut': 'Ctrl+I',
                             'tooltip': _tooltip(c.IMPORT_FILE, 'Import file')},

    c.LOAD_USD:              {'label': 'Reference WorkFile (ma)',
                             'icon': qtawesome.icon('fa5s.dollar-sign', color='white', opacity=0.7),
                             'tooltip': _tooltip(c.REFERENCE_WORKFILE,
                                                 'Create reference to the master dev file.')},

    c.REFERENCE_FILE:       {'label': 'Reference',
                             'icon': qicons.qshot.maya3_reference,
                             #'shortcut': 'Ctrl+Shift+R',
                             'tooltip': _tooltip(c.REFERENCE_FILE, 'Create reference')},

    c.REFERENCE_WORKFILE:   {'label': 'Reference WorkFile (ma)',
                             'icon': qicons.qshot.maya3_reference,
                             'tooltip': _tooltip(c.REFERENCE_WORKFILE,
                                                 'Create reference to the master dev file.')},

    c.REFERENCE_DEFAULT:    {'label': 'Reference',
                             'icon': qicons.qshot.maya3_reference,
                             'shortcut': 'Ctrl+R',
                             'tooltip': _tooltip(c.REFERENCE_WORKFILE,
                                                 'Create reference to default file (usually _rig.mb')},

    c.REFERENCE_PUBFILE:    {'label': 'Reference PubFile (mb)',
                             'icon': qicons.qshot.maya3_reference,
                             'tooltip': _tooltip(c.REFERENCE_PUBFILE,
                                                 'Create reference to the published mb file (if it exists)')},

    c.UNLOAD_REFERENCE:     {'label': 'Unload Reference',
                             'icon': qicons.qshot.maya3_reference_unload,
                             'tooltip': _tooltip(c.UNLOAD_REFERENCE, 'Unload Reference')},

    c.LOAD_REFERENCE:       {'label': 'Load Reference',
                             'icon': qicons.qshot.maya3_reference_unload,
                             'tooltip': _tooltip(c.LOAD_REFERENCE, 'Unload Reference')},

    c.REMOVE_REFERENCE:     {'label': 'Remove Reference',
                             'icon': qicons.qshot.maya3_reference_remove,
                             'tooltip': _tooltip(c.REMOVE_REFERENCE, 'Remove Reference')},

    c.REGISTER_EXISTING_FILE: {'label': 'Register',
                               'icon': qicons.actions.database_add,
                               'shortcut': '',
                               'tooltip': _tooltip(c.REGISTER_EXISTING_FILE,
                                                  'Add file to database')},

    c.SAVE_SNAPSHOT:        {'label': 'Snapshot',
                             'icon': qicons.actions.save_blue,
                             'shortcut': 'Ctrl+S',
                             'tooltip': _tooltip(c.SAVE_SNAPSHOT,
                                                 'Save a snapshot of currently open file')},

    c.SAVE_AS:              {'label': 'Save As',
                             'icon': qicons.actions.save_blue,
                             'shortcut': 'Ctrl+S',
                             'tooltip': _tooltip(c.SAVE_AS,
                                                ('Save the currently open file as selected file.\n'
                                                 'If a file already exists in that location, it will be overwritten'))},

}

class Command(QtCore.QObject):
	"""Not actually an action, but uses Qt signals, so it has to be a
	QObject instance. This gonna be refactored"""
	_log = loggers.getLogger(__name__+'.Command')

	def __init__(self, widget, app=None, operation='', **kwargs):
		# type: (QWidget | None, QloadApp | QloadGuiApp, str)
		assert isinstance(operation, basestring)
		if kwargs:
			qshot.RAISE_HELL('kwargs')

		##self._log.debug(str(self))
		#super(Command, self).__init__(widget)

		# Domt register to App - this is recreated on App restart
		self.app = app
		self._options = kwargs
		self._operation = operation or getattr(self, '_operation', None)
		self._name = self.__class__.__name__
		self.DICT = self.__dict__

	def raise_exception(self, err):
		self._log.error(repr(err))
		six.reraise(*sys.exc_info())

	def execute(self, filepath, variation):
		raise Exception('Must be implemented on child class')


class ImportCommand(Command):
	_log = loggers.getLogger(__name__+'.ImportCommand')

class LoadUsdCommand(Command):
	_log = loggers.getLogger(__name__+'.ImportCommand')

##	def __init__(self, widget, manager, APPX, integrator, operation='', **kwargs):
##		super(LoadUsdCommand, self).__init__(
##		    widget, manager, APPX, integrator, operation, **kwargs
##		)

	def execute(self, filepaths, variation, context=None):
		context = context or self.app.context
		if filepaths:
			if isinstance(filepaths, basestring):
				filepath = [filepaths]
		else:
			# I really don't understand how all this fits together :-<
			from ..load import _get_usd__oh_i_dont_know
			tpl_args, rootdir, usdfile, stepdir = _get_usd__oh_i_dont_know(
				context.first_entity, 'foo'
			)

##			entity = context.first_entity
##			tpl_args = {
##				'template': entity['project']['path_template'],
##				'asset': entity['code'],
##				'type': entity['type'].lower(),
##				'projectdir': entity['project']['path_root']
##			}
##			rootdir = qtemplates._get_value('assetdir', **tpl_args)
			filepaths = [usdfile]

		existing, missing = [], []
		for p in filepaths:
			if Path(p).exists():
				existing.append(p)

		if existing:
			self.result = self.load_usd(existing)
			return True
		else:
			self.app.window._showMessagebox(
			    'warn', "Could not find %s" % ', '.join(missing)
			)
			return False

	def load_usd(self, filepaths):
		if isinstance(filepaths, basestring):
			filepaths = [filepaths]
		if c.MAYA:
			try:
				from qsd.tools.maya.reference_usd_asset import reference_usd_asset # type: ignore
			except:
				sys.path.append(r'S:\pipeline\qscripts\qsd\qsd-dev')
				from qsd.tools.maya.reference_usd_asset import reference_usd_asset # type: ignore

			for pth in filepaths: # pth = filepaths[0]
				# Seems Context is no lomnger passed here.
				# That's pretty lame, but deal with it later...
				splat = pth.split('/')
				if c.MAYA:
					reference_usd_asset(
						assetPath=str(pth),
						assetType=splat[-3],
						namespace=splat[-2]
					)
		else:
			for pth in filepaths: # pth = filepaths[0]
				pth.selectfile()
		return True


class LaunchFile(Command):
	_log = loggers.getLogger(__name__+'.LaunchFile')

	def execute(self, filepath, variation):
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariant)

		self._log.info('%s - %s' % (filepath, qshot._entity_hash(variation['entity'])))
		command = 'qstart maya %s -file "%s"' % (variation.project['code'], filepath)
		print(command)
		#os.system('start ' + command)
		return True


def enabled_actions(projectfile, context):
	if not projectfile:
		return []
	enabled = ['open_parent', 'add_favorite']
	current_selected   = lib.is_loaded_in_hostapp(projectfile, caller='enabled_actions')
	current_referenced = lib.is_referenced_in_hostapp(projectfile, caller='gui_display')

	if not projectfile['id'] and projectfile['dev']['exists']:
		if not c.MAYA or current_selected: # maybe enable on all files that exist?
			enabled.extend('register')

	if projectfile['dev']['exists']:
		enabled.extend([c.LAUNCH_FILE,
		                c.CREATE_VARIATION,
		                c.CREATE_THUMBNAIL])
		if current_selected:
			# Current file is selected in gui
			enabled.extend([c.OPEN_FILE,
			                c.SAVE_SNAPSHOT,])
		else:
			if c.MAYA or c.MOCK_MAYA:
				if projectfile['dev']['exists']:
					enabled.extend([c.REFERENCE_WORKFILE,
				                    c.OPEN_FILE,
				                    c.SAVE_AS])
				if projectfile['pub']['exists']:
					enabled.extend([c.REFERENCE_PUBFILE,
					                c.IMPORT_FILE])

	elif projectfile['pub']['exists']:
		enabled.append(c.CREATE_THUMBNAIL)
		if c.MAYA or c.MOCK_MAYA:
			enabled.extend([c.IMPORT_FILE,
			                c.REFERENCE_FILE,
			                'reference_default-FUCKNO',
			                c.REFERENCE_PUBFILE,
			                c.OPEN_FILE,
			                c.SAVE_AS])

	if not projectfile['dev']['exists']:
		enabled.append(c.CREATE_FILE)

	if current_referenced:
		# Current file is referenced
		enabled.extend(['integrator_unreference_file',
						c.REMOVE_REFERENCE])

	#if projectfile['dev']['exists'] or projectfile['pub']['exists']

	if  c.MOCK_MAYA or (c.MAYA and _sceneName() != context.filepath):
		enabled.append(c.SAVE_AS)

	# FixMe: This fails if right click happens before context has been set
	##default_paths = paths.get_default_paths([context.entity])
	##rigfile = [x for x in default_paths if x['step'] == 'rig']
	##if rigfile and rigfile!=projectfile and rigfile[0]['pub']['exists']:
	##	enabled.append('reference_default-FUCKNO')

	return enabled


def _set_actions_enable(self, sourceData, enable=None):
	if not enable:
		enable = enabled_actions(sourceData, self.context)
	for k, ac in self._toolBar._actions.items():
		if k==c.SAVE_SNAPSHOT\
		   and hasattr(self, 'SAVING_SNAPSHOT_DONT_ENABLE_BUTTON'):
			ac.setEnabled(False)
		elif k in enable:
			ac.setEnabled(True)
		else:
			ac.setEnabled(False)

def _sceneName():
	return Path(mc.file(q=True, sceneName=True))