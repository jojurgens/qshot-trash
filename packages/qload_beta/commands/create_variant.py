# -*- coding: utf-8-*-

from qshot import Path, ArgumentError
from qshot.qt import QtCore, QtGui
try:
	import qtemplates
except:
	from qshot.lib import qtemplates
from . import command_manager

import logging
from qshot.filesys.create_files import create_mayafile_from_template
from .. import constants as c
from ..commands import command_manager


class CreateAssetVariant(command_manager.Command):
	_operation = c.CREATE_VARIATION

	_log = logging.getLogger(__name__+'.CreateAssetVariant')
	shit_created = QtCore.Signal(str, object) # filepath, variant

	def execute(self, source_path, source_variation, step='', target_name=''):
		if not target_name:
			if self.app.window:
				target_name, ok = QtGui.QInputDialog.getText(
					self.app.window,
					'Create Variantasjon',
					(u"Please enter name of the new variant."
					u"\nPlease no stupid stuff like æøå, spaces, hyphens etc!"
					u"\nUse camelCase - For example: superWet - not super_wet or SuperWet"))
				if not ok:
					return False
			else:
				raise ArgumentError('target_name')

		targetfile, message = create_variation(
			entity = source_variation.entity,
			name = target_name,
			step = source_variation.step,
			sourcefile = source_variation.dev_path,
			targetfile = ''
		)
		self.app.show_message(message)
		self.result = targetfile
		targetfile.selectfile()
		self.shit_created.emit(self.result, None)
		return self.result


def create_variation(entity, name, step, sourcefile, targetfile=''):
	# Standalone function that does not require gui
	assert entity['entity_type'] == 'Asset'

	tpl_args = {
        'template':   entity['project']['path_template'],
        'asset':      entity['code'],
        'type':       entity['type'].lower(),
        'step':       step,
        'variation':  name,
        'version':    1,
        'projectdir': entity['project']['path_root']
       }

	if targetfile:
		targetfile = Path(targetfile)
	else:
		targetfile = qtemplates._get_value('asset_workfile', **tpl_args)

	if sourcefile and sourcefile.exists():
		Path(sourcefile).copy(targetfile)
		# boo boo boo
		message = (
	        'Copied the the default variant\'s Maya scene'
	        '\n{sourcefile}'
			'\n\n to new variant:'
			'\n\n{targetfile}'
	        .format(**locals()))
	else:
		result = create_mayafile_from_template(
			entity['project'], entity, step, targetfile
		)
		message = (
	        'Created Maya scene: {targetfile}'
	        .format(**locals())
		)

	return targetfile, message