from __future__ import print_function
import qshot
from qshot.programs.rv import _AudioPath, _AudioOffset, _SourcePath, _FrameNumber
import  qshot.lib.qtemplates as qtp
import qshot.filesys.version_path as vpath
from qshot.sql.helpers import json_decode


class CutItem(qshot.sdict):
	def __init__(self, shot, version, options, **kwargs):
		self._source_entity_type = shot['entity_type']
		if self._source_entity_type == 'Version' and not version:
			version = shot

		self.code = shot['code']
		self.format = 'imseq'

		#self._play_handles = options['play_handles']
		self._projectdir = shot['project']['path_root']
		self._path_base = version['path_base']
		self._handles = options['play_handles']

		self.source = qtp.join_rootdir(self._projectdir, self._path_base)
		if self.source.endswith('.%s'):
			if options['format'] == 'fullres' and 'exr' in version['_filetypes']:
				ext = 'exr'
			else:
				ext = 'png' if 'png' in version['_filetypes'] else 'jpg'
			self.source = self.source.replace('.%s', '.' + ext)


		if shot['audio']:
			self.audio = qtp.join_rootdir(self._projectdir, shot['audio'])
			#self.audio_offset_frames = shot['audio_offset'] or 0

		# Now for the hard part...
		self._shot_in     = shot['cut_in']  # type: int
		self._shot_out    = shot['cut_out']  # type: int
		self._version_in  = version['source_in']  # type: int
		self._version_out = version['source_out']  # type: int


		self._with_handles = {}
		if version['blast_version'] == 1:
			# Playblasts since HeltSuper/Kardemomme save their head/tail on the versions, so use that
			self._with_handles['cut_in'] = self._version_in - version['head']
			self._with_handles['cut_out'] = self._version_out + version['tail']
			self._with_handles['audio_offset'] = shot['audio_offset'] - version['head']
			self._with_handles['foo'] = 1
		else:
			# Handles aren't actually stored on versions, except for playblast,
			# so best we can do is just play the whole version
			self._with_handles['cut_in'] = self._version_in
			self._with_handles['cut_out'] = self._version_out
			diff = self._shot_in - self._version_in
			self._with_handles['audio_offset'] = shot['audio_offset'] - diff
			self._with_handles['foo'] = 2

		self._without_handles = {
			'cut_in': self._shot_in,
			'cut_out': self._shot_out,
			#'audio_offset': shot['audio_offset']
		}
		if version['head']:
			self._without_handles['audio_offset'] = shot['audio_offset'] - version['head']
			self._without_handles['foo'] = 1
		elif self._shot_in - self._version_in == 2:
			self._without_handles['audio_offset'] = shot['audio_offset'] - 2
			self._without_handles['foo'] = 2
		else:
			self._without_handles['audio_offset'] = shot['audio_offset']
			self._without_handles['foo'] = 3

		cut = self._with_handles if self._handles else self._without_handles
		self.cut_in = cut['cut_in']
		self.cut_out = cut['cut_out']
		self.audio_offset_frames = cut['audio_offset']

		if options['audio_offset']:
			# Add additional default offset
			self.audio_offset_frames -= options['audio_offset']

	def copy(self):
		# compatibility hack
		return self