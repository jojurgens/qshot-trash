from __future__ import print_function
import qshot
from qshot import Path

# Oh man, this was never changed, so actually beta functionality from 2016 is disabled.
# Leaving it here as testament to my incompetence
BETA = qshot.__version__.startswith('2.4')

PLAY_QUICKTIME_HACK = qshot.HOSTNAME in ('virtuell01',) # 2016-01-12 13:33:20
DEFAULT_FPS = 24 # dbconfig

def get_playlist_from_shotlist(page, entities, step_DEPRECATED='',
                               quicktime_TEMP_HACK=False,
                               quicktime_TEMP_HACK2=False,
                               PAGE_TYPE=None, STEP=None, OPTIONS=None,
                               STEP_when_called_from_another_script=None):
	"""Extracts Rv playlist data from a list of Shot or Version entities"""
	if page is not None:
		if OPTIONS or PAGE_TYPE:
			raise qshot.ArgumentError('Cannot pass both page and page_type/options')
		OPTIONS = page.config_global['playback'].copy()
		PAGE_TYPE = page.page_type

	if PAGE_TYPE == 'Sequence':
		if not BETA:
			import qshot.reader2
		if STEP_when_called_from_another_script:
			# dont think this is in use - maybe MovieDrop?
			STEP = STEP_when_called_from_another_script
		else:
			print('force date as playback step with sequence')
			STEP = 'date'#self.step

		entities = _fetch_version_data(entities, STEP, qshot)
		# 2.6.5 Jan 2017
		""""
		if BETA:
			entities = api.find('Shot', sequence_id=[e['id'] for e in entities])
			entities._SHITFUCK_ITER_HACK = True
			entities.execute(True, 'get_playlist_from_shotlist')
			entities.fetch_master_versions(STEP)
		else:
			entities = qshot.reader2.get_shots_in_sequences(
			                                 entities, versions=True, step=STEP)
			# 2.5.2 add tasks
			qshot.reader2._fetch_linked_tasks('Shot', entities, inject=True)
		"""

	# --------------------------------------------------------------------------
	if any([e['entity_type']=='Take' for e in entities]):
		print('Quick and dirty play take hack') # 2014-06-13
		from qshot.sql.model import Take
		takes = Take.find(Take.id.in_([e['id'] for e in entities]),
		                  joinedload=['versions','audio_file'])

		playback_shots = []
		for take in takes:
			if not take.versions:
				continue # todo: show placeholder?
			v = take.versions[-1]#.extract()
			# silly billy 2014-06-13: normally offset is negative, but on takes
			# it is positive. This needs mega improve, man
			if take.audio_offset:
				audio_offset_hack = take.audio_offset * -1
			else:
				audio_offset_hack = 0

			playback_shots.append({
			    '_entity': take,
			    '_version':v,
			    'code':    v['code'],
			    'cut_in':  v['source_in'],
			    'cut_out': v['source_out'],
			    'rotate':  v['rotate'],
			    'source':  v.pathXX(),
			    'audio':   take.audio,
			    # todo 2014-06-13: cleanup audio_offset
			    'audio_offset_frames': audio_offset_hack,
			    'hello-2sd2': '234122mk'
			})
			_set_fps(playback_shots[-1], OPTIONS) ## [t['fps'] for t in playback_shots]

		if OPTIONS:
			OPTIONS.pop('playback_format', None)
			OPTIONS = dict((str(k), v) for k,v in OPTIONS.items())
		return OPTIONS, playback_shots
	# --------------------------------------------------------------------------
	# end take specific hack
	playback_shots = []
	for e in entities:
		# debug vars
		_entity_id = e.get('ID', e.get('id'))
		_entity_code = e.get('code')
		_entity_type = e['entity_type']

		# todo: head/tail (from version)
		if e['entity_type']=='Shot': # QVISTEN HACK 2014-03
			def ADD_SHOT(playback_shots, e):
				# Of course having functions wrapped inside functions here is absurd,
				# but we'll keep it like this for a while to make diffing with older
				# versions of Qshot easier
				import qshot
				# odd/kristin Quicktime hack was here
				if OPTIONS.get('skip_omit')\
				   and (e['status']=='omt'
				        or (e['projectname']=='solan3' and e['status']=='hld')):
					# Skip shots whose status has been set to Omit
					return

				if OPTIONS.get('skip_subshots')\
				   and e.get('parent_id') and len(entities) > 1:
					return

				source = ''
				version = e.get('version_latest', {})
				# Get the audio path and the default offset from shot.
				audio, audio_offset = e['audio'], e['audio_offset']
				if audio and ':' not in audio:
					# Cheap fix for project-relative paths
					audio = '%s/%s' % (e['project']['path_root'], audio)
				no_handles = False

				if not version:
					# No version to play here, so just show black for 10 frames
					# Todo: Many ways to handle this. Should be configgable:
					#   * Show shot thumbnail
					#   * Play whole range (for audio)?
					# 2014-09-30 - Add empty cuts when no version - this is godamn failing
					# 2015-08-24 - Goddamn fail

					# If play_in/out has been set on the shot, that takes precedence over cut_in/out
					cut_in  = e['play_in']  or e['cut_in']
					cut_out = e['play_out'] or e['cut_out']
					if cut_in is None:
						cut_in = 0
					playback_shots.append({
					    '_entity': e, '_version': '',
					    'code':    e['code'],
					    'format':  'imseq',
					    'cut_in':  cut_in,
					    'cut_out': cut_in + 10,
					    'rotate':  0,
					    'source':  e['code'],
					    'audio':'', 'audio_offset_frames': 0,
					    'hello-get_playlist_from_shotlist': '34e34'})
					return

				# hakke/solan2 animatic audio hack removed
				##				if version['step'] == 'animatic' \
				##				   and version['projectname'] in ('hakkebakke', 'solan2'):
				##					# PROJECT OVERRIDE dbconfig
				##					if version['audio'] == 'x':
				##						# Goddamn Hakkebakke animatic audio bug on q016.0_s002.0 q016.0_s003.0, q012.0_s002.0
				##						audio, audio_offset = None, None
				##					else:
				##						if version['audio']:
				##							audio = version['audio']
				##						if version['audio_offset'] is not None:
				##							audio_offset = version['audio_offset']

				# Knerten4/Elias etc - Goddamn amateur HACK. With some versions
				# we want to use the version frame numbers, not the shot frame numbers.
				# This is sometimes the case with animatics, for example
				# Todo: dbconfig
				if (version['step'] == 'animatic' \
				   and ((version['projectname'] in ('elias','knerten4','kutoppen', 'nsb_app_2017')\
				        or version['_filetypes'].lower() in ('mp4','mov','m4v','avi'))\
				        or (version['step'] == 'shoot' \
				            and version['projectname'] == 'dlfajkdhslfjkhasldjkhfasldjkhf'))):
					# PROJECT OVERRIDE dbconfig
					# perhaps this ought to be the default
					no_handles = True
					#if version['projectname'] != 'knerten4':
					# oh lord
					audio = ''
					audio_offset = 0
					cut_in = version['source_in']
					cut_out = version['source_out']

				elif version['projectname']=='solan':
					# PROJECT HACK! for Todor, December 2016
					# Solan1 framerange may also be set by set_handles()
					cut_in = version['source_in']
					cut_out = version['source_out']

				if BETA and version['step'] == 'animatic' \
				   and version['projectname'] == 'hakkebakke':
					# PROJECT HACK! March 2016
					source = '{path_root}/{path_base}'.format(**version.__dict__)%'mov'

				elif version['step'] == 'shoot' \
				     and version['project']['code'] != 'knerten4':
					# another filthy solan hack
					import qshot.programs.dragon.paths as tpaths
					#if BETA:
					#	resolve_version_paths(version, 'proxy') # 2.4
					takepath = Path(version['path_proxy']).parent.parent
					takedata = tpaths.resolve_takedata_from_path(takepath)
					paths = tpaths.get_paths(**takedata)
					source = paths['frame_hq'].replace('.%s', '.jpg')

				elif BETA:
					resolve_version_paths(version, OPTIONS['format']) # 2.4
					source = version['source_path']

				elif OPTIONS['format']=='fullres':
					source = version['path_fullres']

				else:
					source = version['path_proxy']

				if audio_offset is None:
					audio_offset = 0
				audio_offset += OPTIONS['audio_offset']
				if audio_offset!=0:
					print('GODDAMN AUDIO_OFFSET %s' % audio_offset)
				if not no_handles:
					handles = 0
					import qshot.scratch as scratch
					reload(scratch)
					if BETA:
						listlength = (len(entities) if isinstance(entities, list) \
						              else entities.length())
					else:
						listlength = len(entities)

					if version['projectname']!='solan':
						# PROJECT HACK! - Todor's bug 2016-12-06:
						# We're passing the original entity.cut_in/out
						# to set_handles(), not what has been decided above.
						# Let's only fix this for Solan for now
						cut_in, cut_out = e['cut_in'], e['cut_out']

					cut_in, cut_out, audio_offset = \
				        _set_handles(e, version, OPTIONS,
				                     cut_in, cut_out,
				                     e['play_in'], e['play_out'],
				                     audio_offset,
				                     single_cut = listlength==1)

				rotate = version.get('rotate', 0)
				playback_shots.append({
				    '_entity': e,
				    '_version':version,
				    'code':    e['code'],
				    'format':  'imseq',
				    'cut_in':  cut_in,
				    'cut_out': cut_out,
				    'rotate':  rotate,
				    'source':  source,
				    'audio':   audio,
				    'audio_offset_frames': audio_offset,
				    'hello-get_playlist_from_shotlist': 'ddje9ejk'
				})
				playback_shots[-1]
				# end SHOT
			ADD_SHOT(playback_shots, e)

		elif PAGE_TYPE == 'Version':
			if BETA:
				resolve_version_paths(e, OPTIONS['format'])# 2.4
			playback_shots.append({
			    '_entity': e,
			    '_version':e,
			    'code':    e['shot']['code'],
			    'cut_in':  e['source_in'],
			    'cut_out': e['source_out'],
			    'source':  e['source_path'] if BETA else e['path_proxy'],# 2.4
			    'audio':   e['audio'],
			    'audio_offset_frames': e['audio_offset'],
			    'hello-2sd2': '23-dmk'
			})

		elif PAGE_TYPE == 'Cut':
			if e['shotname'] == 'None':
				continue
			mov = 'G:\hakkebakke\editorial\sequences\%s\shots\comp\%s_comp.mov' % (e['seqname'],e['shotname'])
			playback_shots.append({
			    '_entity': e,
			    '_version':e['version_latest'],
			    'code':    e['shotname'],
			    'cut_in':  e['edit_source_in'],
			    'cut_out': e['edit_source_out'],
			    'source':  mov,#e['version_latest']['path_proxy'],
			    'audio':   '',#e['audio'],
			    'audio_offset_frames': 0,#e['audio_offset'],
			    'hello-2sd2': '7879872'
			})
		elif PAGE_TYPE == 'Playlist':
			playback_shots.append({
			    '_entity': e['shot'],
			    '_version':e['version'],
			    'entity_type': 'Playlistentry',
			    'code':    e['shot']['code'],
			    'cut_in':  e['shot']['cut_in'],
			    'cut_out': e['shot']['cut_out'],
			    'source':  e['version']['path_proxy'],
			    'audio':   e['version']['audio'] or e['shot']['audio'],
			    'audio_offset_frames': e['version']['audio_offset'] or e['shot']['audio_offset'],
			    'hello-2sd2': '898989'
			})

		else:
			raise NotImplementedError(PAGE_TYPE)

	OPTIONS.pop('playback_format', None)
##	OPTIONS.pop('rvpush', None) # cleanup
	OPTIONS = dict((str(k), v) for k,v in OPTIONS.items())


	# final fixes - these may belong in different places
	for cut in playback_shots:
		cut['fps'] = _set_fps(cut, OPTIONS)
		if cut['audio']:
			if ':' not in cut['audio']:
				cut['audio'] = cut['_entity']['project']['path_root'] + '/' + cut['audio']

	return OPTIONS, playback_shots


def _fetch_version_data(entities, STEP, qshot):
	"""
	Only parts of the version data are loaded on the shot page, so in order
	to be able to play everything, we need to fetch more from the database
	first."""
	if BETA:
		entities = api.find('Shot', sequence_id=[e['id'] for e in entities])
		entities._SHITFUCK_ITER_HACK = True
		entities.execute(True, 'get_playlist_from_shotlist')
		entities.fetch_master_versions(STEP)
	else:
		entities = qshot.reader2.get_shots_in_sequences(
		                                 entities, versions=True, step=STEP)
		# 2.5.2 add tasks
		qshot.reader2._fetch_linked_tasks('Shot', entities, inject=True)
	return entities


def _set_fps(cut, rv_options):
	if 'fps' not in cut:
		try:
			cut['fps'] = cut['_entity']['project']['fps']
		except:
			cut['fps'] = rv_options.get('outfps', qshot.constants.FPS_DEFAULT)
	if not cut['fps']:
		cut['fps'] = qshot.constants.FPS_DEFAULT

	if cut['fps']==24 \
	 and ('kongsberg' in cut['source'].lower()\
	      or 'olsenbanden' in cut['source'].lower()):
		cut['fps'] = qshot.constants.FPS_25

	# Qvisten hack - different frame rates in different sequences on Knerten 4
	# Todo 2020: Support per-shot/version frame rates
	if 'knerten4' in cut['source'].lower() \
	   and 'q066.0' in cut['source'].lower():
		cut['fps'] = qshot.constants.FPS_24


def _set_handles(shot, version, options,
                 cut_in, cut_out, play_in, play_out,
                 audio_offset, single_cut=False):
	##print(("_set_handles({shot[code]}, {version[code]}, "
	##       #" {{'playback_range': {options[playback_range]}, 'handle_length': {options[handle_length]} -- }},"
	##       " options,"
	##       " cut_in={cut_in}, cut_out={cut_out}, play_in={play_in}, play_out={play_out},"
	##       " audio_offset={audio_offset}, single_cut={single_cut})\n"
	##       "# play_range=options[playback_range]").format(**locals()))

	projectname, step = version['projectname'], version['step']
	play_range = options['playback_range'].get(projectname)

	if projectname in ('solan2','solan3','hakkebakke'):
		# stop motion playback hack
		if play_range == 'handles':
			# screw handles - it's just a 4+4 frame diff with whole range,
			# and supporting it makes everything much more difficult
			play_range = 'all'

		if play_range == 'all' or (single_cut and play_range != 'handles'):
			cut_in, cut_out = version['source_in'], version['source_out']
			if audio_offset == 10:
				audio_offset = 0
##		elif play_range == 'handles':
##			cut_in = version['source_in'] + 4
##			cut_out = cut_in + shot['cut_duration'] - 4
##			cut_out -= 1 # carl was right, i was wrong

		elif version['step']!='animatic':
			# problem with q045.0_s009.0 - different audio_offset on shot
			if play_in:
				cut_in = play_in
			else:
				cut_in = version['source_in'] + 10

			if play_out:
				cut_out = play_out
			else:
				cut_out = (version['source_in'] + 10) + shot['cut_duration']
				cut_out -= 1 # carl was right, i was wrong

		return cut_in, cut_out, audio_offset

	if play_range == 'all':
		head = cut_in - version['source_in']
		cut_in, cut_out = version['source_in'], version['source_out']
		audio_offset -= head

	elif play_range == 'handles':
		if projectname in options['handle_length']:
			handles = options['handle_length'][projectname]['default']
		else:
			handles = options['handle_length']['default']

		audio_offset -= cut_in - version['source_in'] # i THINK this works
		cut_in -= handles[0]
		cut_out += handles[1]

	elif cut_in and version['source_in']:
		# Offset audio when version has different frame range than shot
		audio_offset -= (cut_in - version['source_in'])

##	print 'HANDLES', version['code']
##	print '     orig:', orig_cut_in, orig_cut_out, orig_audio_offset
##	print '      new:', cut_in, cut_out, audio_offset
##	print '     diff:', cut_in-orig_cut_in, cut_out-orig_cut_out, orig_audio_offset-audio_offset
	return cut_in, cut_out, audio_offset