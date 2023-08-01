from __future__ import division, print_function
from qshot.qsix import basestring

import qshot
import qshot.core
import qshot.core.support
from qshot import Path
from qshot import loggers

from ..load import AssetVariation
from .. import constants as c
from .. import lib
from . import bolla as core
from . import command_manager

if c.MAYA:
	from qscripts.apps.maya import qload_commands as qcm  # type: ignore


class ReferenceCommand(command_manager.Command):
	_log = loggers.getLogger(__name__ + '.ReferenceCommand')

	def _GO_BABY_GO(self, filepath, variation, options=None):
		# def reference_file(self, filepath, variation, operation=c.REFERENCE_DEFAULT):
		# _LOG.debug('reference_file')
		if not self._operation:
			raise Exception('operate what?')

		if self._operation == c.UNLOAD_REFERENCE:
			return self.unload_reference(filepath)
		if self._operation == c.REMOVE_REFERENCE:
			return self.remove_reference(filepath)
		elif self._operation == c.LOAD_REFERENCE:
			return self.load_reference(filepath)

		if (
		    self._operation==c.REFERENCE_DEFAULT
		    or (self._operation==c.REFERENCE_PUBFILE and '/dev/' in filepath)
		    ):
			# Reference the rig mb file, for the active asset, regardless of which
			# file happens to be selected in the gui. This is a cheap hack - we
			# simply figure out what the default file would be and reference that.
			# TODO: When referencing multiple files, this method will called be for
			# each reference, and we just change what ``context`` is set to.
			from qshot import filesys

			expected_path = filesys.path_from_entity(
			    variation.entity, variation.step, default_pubfile=True
			)
			if variation.pub_path != expected_path:
				qshot.RAISE_HELL('variation.dev_path != expected_path')
			operation = c.REFERENCE_PUBFILE

		filepath = Path(filepath)
		if not filepath.exists():
			raise core.FileMissingError(core._ERROR_MESSAGES['file_missing'] % filepath)

		namespace = Path(filepath.stem)
		if self._operation == c.REFERENCE_PUBFILE and filepath.ext2 == 'ma':
			filepath = _ma_mb_hack(filepath)

		if self._operation == c.REFERENCE_PUBFILE and '_rig' in filepath:
			namespace = variation.entity['code']

		print(
		    "pymel.core.createReference('%s', namespace='%s', ignoreVersion=True)"
		    % (filepath, namespace)
		)

		if c.MAYA or c.MOCK_MAYA:
			if not c.MAYA:
				Path(filepath).selectfile()
			else:
				qcm.createReference(str(filepath))

		if c.MAYA or c.MOCK_MAYA:
			return True
		return False

	def remove_reference(self, filepath):
		reference = _get_reference(filepath)
		self._log.info('remove_reference: %s' % reference)
		reference.remove()
		return True

	def unload_reference(self, filepath):
		reference = _get_reference(filepath)
		self._log.info('unload_reference: %s' % reference)
		reference.unload()
		return True

	def load_reference(self, filepath):
		reference = _get_reference(filepath)
		self._log.info('load_reference: %s' % reference)
		reference.load()
		return True


def _get_reference(filepath):
	references = lib._get_references(to_dict=True)
	if filepath.lower() not in references:
		# filthy hack ma/mb - doesnt work with new 2023 structure
		filepath2 = filepath.lower().replace('/dev/', '/').replace('.ma', '.mb')
		if filepath2 in references:
			return references[filepath2.lower()]
		raise core.CommandError('%s is not referenced into current scene' % filepath)
	return references[filepath.lower()]


def _ma_mb_hack(filepath, errors='strict'):
	if filepath.ext2 == 'ma':
		filepath2 = filepath.parent.parent / filepath.stem + '.mb'
		if filepath2.exists():
			return filepath2
		elif errors == 'strict':
			raise IntegratorFileMissingError(
			    _ERROR_MESSAGES['file_missing'] % filepath2
			)
		elif errors == 'warn':
			msg = core._ERROR_MESSAGES['file_missing'] % filepath2
			print(msg)
			_LOG.warn(msg)
	return filepath
