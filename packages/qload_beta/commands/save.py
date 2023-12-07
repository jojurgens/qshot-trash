from __future__ import division, print_function
from qshot.qsix import basestring, unicode
import os
import qshot
import qshot.core
import qshot.core.support
from qshot import Path
from qshot import loggers

from ..datatypes import AssetVariant
from .. import constants as c
from . import command_manager


class SaveAsCommand(command_manager.Command):
	_log = loggers.getLogger(__name__ + '.SaveAsCommand')

	def execute(self, filepath, variation):
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariant)

		filepath = Path(filepath)
		try:
			currentfile = command_manager._sceneName().name
			message = (
                "Do you want to save the currently open file (%s) as '%s'?"
                % (currentfile, filepath.name)
            )
		except:
			message = (
                "Do you want to save the currently open file as '%s'?" % filepath.name
            )
		if filepath.exists():
			message += (
                '\nThe file that currently exists in this location will be overwritten.'
            )
		else:
			message += '\nNo file currently exists in this location.'

		if self.app.window._showWindowQuestion(message, "Save As"):
			return self._GO_BABY_GO(filepath, variation)
		else:
			raise qshot.exc.HandledError('User cancelled SaveAsCommand')

	def _GO_BABY_GO(self, targetpath, variation=None):
		"""Save currently open file as target file"""
		if c.MAYA:
			import pymel.core as pc

			Path(targetpath).parent.mkdir()
			pc.renameFile(unicode(targetpath))
			self._log.debug("pc.renameFile('%s')" % targetpath)
			pc.saveFile()
			self._log.debug("# pc.saveFile()")
			return True
		elif c.MOCK_MAYA:
			# This has no effect in standalone Python.... though could probably
			# implement that we COPY the source file instead of doing Save As
			if os.getenv('QLOAD_CURRENT_FILE'):
				Path(os.getenv('QLOAD_CURRENT_FILE')).copy(targetpath)
			else:
				raise Exception('No open file')
			return True
		raise NotImplementedError('save')
