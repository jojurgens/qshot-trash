from __future__ import print_function
import qshot
from qshot.programs.rv import _AudioPath, _AudioOffset, _SourcePath, _FrameNumber
import  qshot.lib.qtemplates as qtp
import qshot.filesys.version_path as vpath
from qshot.sql.helpers import json_decode


class CutItem(qshot.sdict):
	def __init__(self, entity, version, options, **kwargs):
		self._source_entity_type = entity['entity_type']
		if self._source_entity_type == 'Version' and not version:
			version = entity

		self.code = entity['code']
		self.format = 'imseq'

		#self._play_handles = options['play_handles']
		self._projectdir = entity['project']['path_root']
		self._path_base = version['path_base']

		self._head = version['head'] # type: int
		self._tail = version['tail'] # type: int

		# if not any([self._head, self._tail]):
		# if version['source_in'] == entity['cut_in'] - 2 and version['source_out'] == shot['cut_out'] + 2: # self._guessed_head_tail = False

		if self._source_entity_type=='Version':
			self.cut_in  = version['source_in'] # type: int
			self.cut_out = version['source_out'] # type: int
		else:
			# Using cut in/out from entity (usually shot), rather than version's
			# Might want more finegrained control of this eventually
			self.cut_in  = entity['cut_in'] # type: int
			self.cut_out = entity['cut_out'] # type: int

		if entity['audio']:
			self.audio = qtp.join_rootdir(self._projectdir, entity['audio'])
			self.audio_offset_frames = entity['audio_offset'] or 0

##		self.version_in = version['source_in'] # type: int
##		self.version_out = version['source_out'] # type: int
##		self.shot_audio = shot['audio'] # type: str
####		self.shot_audio_offset = shot['audio_offset'] # type: int
##		self.version_audio = version['audio'] # type: str
####		self.version_audio_offset = version['audio_offset'] # type: int
		# Actually, doesnt matter. We'll use shots's cut_in/out for now


		sourcepath = qtp.join_rootdir(self._projectdir, self._path_base)
		if sourcepath.endswith('.%s'):
			if options['format'] == 'fullres' and 'exr' in version['_filetypes']:
				ext = 'exr'
			else:
				ext = 'png' if 'png' in version['_filetypes'] else 'jpg'
			sourcepath = sourcepath.replace('.%s', '.' + ext)

		self.source = _SourcePath(sourcepath, 'CutItem')
		self.audio = ''
		self.audio_offset_frames = 0

##		#if qshot._SHOTS_USE_VERSION_AUDIO and self.version_audio:
##		#	audio = qtp.join_rootdir(self.projectdir, version['audio'])
##		#	self.audio = _AudioPath(audio, 'CutItem-version-audio')
		if entity['audio']:
			audio = qtp.join_rootdir(self._projectdir, entity['audio'] )
			self.audio = _AudioPath(audio, 'CutItem-shot-audio')
			if entity['audio_offset']:
				self.audio_offset_frames = _AudioOffset(
					entity['audio_offset'] + self._head, 'CutItem-shot-audio')
			self.audio_offset_frames = _AudioOffset(
				entity['audio_offset'] or 0, 'CutItem-shot-audio')
		else:
			self.audio = _AudioPath('', 'CutItem-no-audio')
			self.audio_offset_frames = _AudioOffset(0, 'CutItem-no-audio')

	def copy(self):
		# compatibility hack
		return self

def add_shot_2021(entity, version, options):
	# I'm, relatively certain that add_shot_2021 is used when playling
	# cache_anim and blasts, while the older add_shot is used or renders,
	# comp etc
	# ToDo: Merge this crap. Merge add_shot() and add_version()

	if options.get('skip_omit') and shot['status']=='omt':
		# Skip shots whose status has been set to Omit
		return

	entry = CutItem(shot, version, options)

	sourcepath = qtp.join_rootdir(
		shot['project']['path_root'],
		version['path_base']
	)
	ext = 'png' if 'png' in version['_filetypes'] else 'jpg'
	source = _SourcePath(sourcepath.replace('.%s', '.'+ext), 'add_shot_2021')


	meta = {
		'play_handles': options['play_handles'],
		'projectdir': shot['project']['path_root'],
		'path_base': version['path_base'],
	}

	meta['shot_in'],        meta['shot_out']             = shot['cut_in'],         shot['cut_out']
	meta['version_in'],     meta['version_out']          = version['source_in'],   version['source_out']
	meta['shot_audio'],     meta['shot_audio_offset']    = shot['audio'],          shot['audio_offset']
	meta['version_audio'],  meta['version_audio_offset'] = version['audio'],       version['audio_offset']
	meta['head'],           meta['tail']                 = version['head'],        version['tail']

	if qshot._SHOTS_USE_VERSION_AUDIO and version['audio']:
		audio = qtp.join_rootdir(shot['project']['path_root'], version['audio'])
		audio = _AudioPath(audio, 'add_shot_2021-version-audio')
	elif shot['audio']:
		audio = qtp.join_rootdir(
			shot['project']['path_root'],
			shot['audio']
		)
		audio = _AudioPath(audio, 'add_shot_2021-shot-audio')
	else:
		audio = _AudioPath('', 'add_shot_2021-no-audio')

	if options['play_handles']:
		comment = 'with handles'
		cut_in       = _FrameNumber(version['source_in']  - version['head'], comment)
		cut_out      = _FrameNumber(version['source_out'] + version['tail'], comment)
		offset = (version['audio_offset'] or shot['audio_offset'] ) - version['head']
		audio_offset = _AudioOffset(offset, comment) # verified
	else:
		comment = 'no handles'
		cut_in       = _FrameNumber(version['source_in'], comment)
		cut_out      = _FrameNumber(version['source_out'], comment)
		offset = version['audio_offset'] or (shot['audio_offset'] or 0)
		offset2 = offset - version['head']
		audio_offset = _AudioOffset(offset2, comment) # verified on HES q027.0_s002.0

	cut_entry = {
		'code':    shot['code'],
		'format':  'imseq',
		'cut_in':  cut_in,
		'cut_out': cut_out,
		'rotate':  version.get('rotate', 0),
		'source':  source,
		'audio': audio,
		'audio_offset_frames': audio_offset,
		'hello-add_shot_2021': '2023823hes'
	}
	cut_entry['_meta'] = meta
	cut_entry['_entity'] = shot
	cut_entry['_version'] = version
	return cut_entry
