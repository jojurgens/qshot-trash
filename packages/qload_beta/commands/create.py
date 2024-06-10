from __future__ import division, print_function
from qshot.qsix import basestring

from qshot import Path
from qshot import loggers
from qshot.qt import QtCore  ##, QtGui

from ..datatypes import AssetVariant
from .. import constants as c
from . import command_manager
from . import bolla as core


class CreateCommand(command_manager.Command):
	_log = loggers.getLogger(__name__ + '.CreateCommand')
	shit_created = QtCore.Signal(str, object)  # filepath, variation

	def execute(self, filepath, variation):
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariant)

		# If trying to open a file that does not exist...
		# OpenCommand.execute() > self._manager.create_file(filepath, variation)
		self._log.info('%s - %s' % (filepath, variation))

		if filepath.exists():
			self.app.show_warning('File already exists: %s' % filepath, 'File exists')
			return False
		self.result = self._GO_BABY_GO(filepath, variation)

		#if self.result is not False:
		#	self.shit_created.emit(filepath, variation)
		return self.result

	def _GO_BABY_GO(self, filepath, variation):
		# copy default ma or nk file, depending on extension
		if filepath.ext in ('.ma', '.mb'):
			if c.NUKE or c.RV:
				raise core.CommandError('`create_file` only works with Maya')

			self._log.debug("# create_file > create_asset_step_files")

			# I can't remember where the filepath value originates from, but
			# create_asset_step_files ALSO figures out the filepath for us. Which
			# is better. I dont know. Just hacking this now, will clean up once we
			# move QLoad to 3.0
			from qshot.filesys.create_files_gui import create_asset_step_files
			result = create_asset_step_files(
				widget = None,
				entity = variation.entity,
				step = variation.step,
				#task = None,# context.task,
				create_rootdir = True,
				debug = {'expected_filepath': filepath}
			)
			return result not in (None, False)

		raise NotImplementedError('create')
