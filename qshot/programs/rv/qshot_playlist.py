from __future__ import print_function
import qshot
from qshot import Path, constants, loggers2, api
from qshot.lib.error_reporting import report_message
from qshot.programs.rv import _AudioPath, _AudioOffset
import qshot.projectpaths.version_path as version_path

LOG = loggers2.getLogger(__name__)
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
			raise qshot.exc.ArgumentError('Cannot pass both page and page_type/options')
		OPTIONS = page.config_global['playback'].copy()
		PAGE_TYPE = page.page_type

	if PAGE_TYPE == 'Sequence':
		if STEP_when_called_from_another_script:
			# dont think this is in use - maybe MovieDrop?
			STEP = STEP_when_called_from_another_script
		else:
			print('force date as playback step with sequence')
			STEP = 'date'#self.step

		from qshot import api
		entities = api._fnd('Shot', sequence_id=[e['id'] for e in entities], map_entity=False)
		entities.fetch_master_versions(STEP)

	# --------------------------------------------------------------------------
	if entities[0]['entity_type']=='Slate':
		LOG.debug('Slate playback: Fetch shots & versions from database')
		entities = _get_slate_versions(entities)

	elif any([e['entity_type']=='Take' for e in entities]):
		LOG.warn('Quick and dirty play take hack') # 2014-06-13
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
				audio_offset_hack = _AudioOffset(take.audio_offset * -1, 'take-hack1')

			else:
				audio_offset_hack = _AudioOffset(0, 'take-hack2')

				playback_shots.append({
			    '_entity': take,
			    '_version':v,
			    'code':    v['code'],
			    'cut_in':  v['source_in'],
			    'cut_out': v['source_out'],
			    'rotate':  v['rotate'],
			    'source':  v.pathXX(),
			    'audio':   _AudioPath(take.audio, 'take'),
			    # todo 2014-06-13: cleanup audio_offset
			    # todo 2020-08-29: maybe it's time to cleanup audio_offset now
			    'audio_offset_frames': audio_offset_hack,
			    'hello-2sd2': '234122mk'
			})
			_set_fps(playback_shots[-1], OPTIONS) ## [t['fps'] for t in playback_shots]
			playback_shots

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
		if e['entity_type']=='Shot':
			# Terrible amount of project-specific hacks coming up...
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

				# Get the audio path and the default offset from shot data.
				audio = _AudioPath(e['audio'] or '', 'shot-audio')
				audio_offset = _AudioOffset(e['audio_offset'] or 0, 'shot-audio')
				if audio and ':' not in audio and not audio.startswith('//'):
					# Cheap fix for project-relative paths
					audio = _AudioPath('%s/%s' % (e['project']['path_root'], audio), 'audio-2')
				no_handles = False

				if not version or version=='deferred_load':
					playback_shots.append(_add_placeholder(e))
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
				   and ((version['projectname'] in ('elias','knerten4','kutoppen', 'nsb_app_2017','solan')\
				        or version['_filetypes'].lower() in ('mp4','mov','m4v','avi')))):
					no_handles = True
					audio = _AudioPath('', 'animatic-hack')
					audio_offset = _AudioOffset(0, 'animatic-hack')
					cut_in = version['source_in']
					cut_out = version['source_out']

				elif version['projectname']=='solan':
					# PROJECT HACK! for Todor, December 2016
					# Solan1 framerange may also be set by set_handles()
					cut_in = version['source_in']
					cut_out = version['source_out']

				elif version['projectname']==qshot.KARDEMOMMEBY and version['step'] == 'shoot':
						cut_in = version['source_in']
						cut_out = version['source_out']
						no_handles = True

				elif version['projectname']=='knerten5':
					if version['step'] in ('shoot', 'track', 'layout'):
						cut_in = version['source_in']
						cut_out = version['source_out']
						no_handles = True # hack
					else:
						cut_in = e['cut_in']
						cut_out = e['cut_out']

				if version['step'] == 'shoot' \
				     and version['project']['code'] not in ('knerten4', 'knerten5',
															qshot.KARDEMOMMEBY, 'momme'): # dbconfig
					# another filthy solan hack
					import qshot.sm.takepaths as tpaths
					takepath = Path(version['path_proxy']).parent.parent
					takedata = tpaths.resolve_takedata_from_path(takepath)
					paths = tpaths.get_paths(**takedata)
					source = paths['frame_hq'].replace('.%s', '.jpg')

				elif OPTIONS['format']=='fullres':
					source = version['path_fullres']

				else:
					source = version['path_proxy']

				##if audio_offset is None:
				##	audio_offset = 0
				if OPTIONS['audio_offset']:
					# Audio offset set in preferences - used at Q when playing on TV where audio goes out of sync
					audio_offset += _AudioOffset(audio_offset + OPTIONS['audio_offset'],
												 audio_offset._hello + '/offset')
				##if audio_offset!=0:
				##	print('GODDAMN AUDIO_OFFSET %s' % audio_offset)

				if not no_handles and not (version['projectname']=='knerten5'
				                           and version['step'] in ('shoot', 'track', 'layout')): # hack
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
				                     single_cut = len(entities)==1)
					audio_offset = _AudioOffset(audio_offset, 'audio offset with handles')

				playback_shots.append({
				    '_entity': e,
				    '_version':version,
				    'code':    e['code'],
				    'format':  'imseq',
				    'cut_in':  cut_in,
				    'cut_out': cut_out,
				    'rotate':  version.get('rotate', 0),
				    'source':  source,
				    'audio':   audio,
				    'audio_offset_frames': audio_offset,
				    'hello-get_playlist_from_shotlist': 'ddje9ejk'
				})
				playback_shots[-1]
				# end SHOT
			ADD_SHOT(playback_shots, e)

		elif PAGE_TYPE == 'Version':
			playback_shots.append({
			    '_entity': e,
			    '_version':e,
			    'code':    e['code'],
			    'cut_in':  e['source_in'],
			    'cut_out': e['source_out'],
			    'source':  e['path_fullres'] if OPTIONS['format']=='fullres' else e['path_proxy'],
			    'audio':   _AudioPath(e['audio'] or '', 'version-audio'),
			    'audio_offset_frames': _AudioOffset(e['audio_offset'], 'version-audio'),
			    'hello-2sd2': '23-dmk',
				'rotate': version.get('rotate', 0)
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
		elif PAGE_TYPE in (constants.PLAYLIST_PAGETYPE, ): # constants.REVIEW_PAGETYPE,
			playback_shots.append({
			    '_entity': e,
			    '_version':e['version'],
			    'entity_type': PAGE_TYPE,
			    'code':    e['code'],
			    'cut_in':  e['cut_in'],
			    'cut_out': e['cut_out'],
			    'source':  e['version']['path_proxy'],
			    'audio':   e['audio'] or e['audio'],
			    'audio_offset_frames': e['audio_offset'],
			    'hello-2sd2': '98292e8'
			})
		elif PAGE_TYPE=='Slate':
			x = _add_slate(e)
			playback_shots.append(x)
		else:
			raise NotImplementedError(PAGE_TYPE)
	for entry in playback_shots:
		if '.dgn' in entry['source']:
			entry['source'] = momme_takepath_hack(entry['source'])

	OPTIONS.pop('playback_format', None)
##	OPTIONS.pop('rvpush', None) # cleanup
	OPTIONS = dict((str(k), v) for k,v in OPTIONS.items())

	# final fixes - these may belong in different places
	for cut in playback_shots:
		cut['fps'] = _set_fps(cut, OPTIONS)
		if cut['audio']:
			if ':' not in cut['audio'] and not cut['audio'].replace('\\', '/').startswith('//'):
				# same as above?
				cut['audio'] = _AudioPath(cut['_entity']['project']['path_root'] + '/' + cut['audio'], 'audio-4')
	return OPTIONS, playback_shots

def _add_placeholder(e):
	# No version to play here, so just show black for 10 frames
	# Todo: Many ways to handle this. Should be configgable:
	#   * Show shot thumbnail
	#   * Play whole range (for audio)?
	# 2014-09-30 - Add empty cuts when no version - this is godamn failing
	# 2015-08-24 - Goddamn fail
	# 2020-09-15 - Seriously!
	##report_message('Version deferred load', level='debug',
	##               extra_data=qshot._entity_hash(e))

	# If play_in/out has been set on the shot, that takes precedence over cut_in/out
	cut_in  = e['play_in']  or e['cut_in']
	cut_out = e['play_out'] or e['cut_out']
	if cut_in is None:
		cut_in = 0
	return {
        '_entity': e,
        '_version': '',
        'code':    e['code'],
        'format':  'imseq',
        'cut_in':  cut_in,
        'cut_out': cut_in + 10,
        'rotate':  0,
        'source':  e['code'],
		'audio': _AudioPath('', 'placeholder'),
		'audio_offset_frames': _AudioOffset(0, 'placeholder'),
        'hello-get_playlist_from_shotlist': '34e34'}

def _get_slate_versions(entities):
	from qshot.sql import model as m
	takequery = m.Take.query(joined_load=['versions'])\
			     .join(m.Slate)\
			     .filter(m.Slate.id.in_([e['id'] for e in entities]))
	takes = takequery.all()
	if len(entities)==1:
		# Play all takes in slate, with beuaty first
		first = [t for t in takes
				 if t.layer.lower()=='beauty'
				 and t.status!='rej' ]
		second = [t for t in takes
				  if t.layer.lower() not in ('beauty', 'black')
				  and t.status!='rej']
		entities2 = []

		if not first + second:
			# No takes - play shot instead
			shots = api.find('Shot', code=entities[0]['shotnames'].split(' '))
			shots.fetch_master_versions()
			return shots

		for take in first + second:
			versions = [v for v in take.versions if v.step=='shoot']
			if versions:
				take.version_latest = versions[-1]
				entities2.append(take)
		return entities2
	else:
		# Try to find a take to play (first try with dummy, then beauty and then
		# with anything else if nothing found. For slates that do not have any
		# takes, play the latest version from all linked shots
		slates = dict((e['id'], None) for e in entities)
		playback_order = [e['id'] for e in entities]

		slates_w_no_takes = []
		for i, slate in enumerate(entities):
			slate_id = slate['id']
			takes = m.Take.find(m.Take.slate_id==slate_id,
								joined_load=['versions'])
			for t in takes:
				if not slates[slate_id]:
					dummy_take = [t for t in takes
								  if 'dummy' in t.layer.lower()
								  and t.status!='rej'
								  and t.versions]
					if dummy_take:
						slates[t.slate_id] = dummy_take[-1]
					else:
						beauty_takes = [t for t in takes
										if 'beauty' in t.layer.lower()
										and t.status!='rej'
										and t.versions]
						if beauty_takes:
							slates[t.slate_id] = beauty_takes[-1]
						else:
							any_takes = [t for t in takes
										 if t.status!='rej'
										 and t.versions]
							if any_takes:
								slates[t.slate_id] = any_takes[0]
			if slates[slate_id]:
				slates[slate_id]._PLAYBACK_ORDER = i

		# Make sure eavh take we're gonna play have a version.
		# We'll use shot versions (usually animatic) for the rest
		slates_w_no_takes = []
		entities2 = []
		for slate_id, take in slates.items():
			if not take:
				slates_w_no_takes.append(slate_id)
			else:
				versions = [v for v in take.versions if v.step=='shoot']
				if versions:
					take.version_latest = versions[0]
					take._SLATE_ID = slate_id
					entities2.append(take)
				else:
					slates_w_no_takes.append(slate_id)

		if slates_w_no_takes:
			# Okay, so now we have all the takes for slates that have been shot.
			# For any remaining slates, we'll play the latest shot version
			slates = m.Slate.find(m.Slate.id.in_(slates_w_no_takes), joined_load=['shots'])
			shots = []
			for sl in slates:
				for s in sl.shots:
					if s not in shots and not s.retired:
						s._SLATE_ID = sl.id
						shots.append(s)

			# Stupid stuff. This will work better in api 3.5
			shots2 = []
			for s in shots:
				shots2 = api.find('Shot', id=s.id)
				shots2.fetch_master_versions('shoot')
				shots2[0]['_SLATE_ID'] = s._SLATE_ID
				entities2.append(shots2[0])

		entities_by_slate_id = dict((e['_SLATE_ID'], e) for e in entities2)
		entities_ordered = [entities_by_slate_id[slate_id] for slate_id in playback_order]
		return entities_ordered

def _add_slate(e):
	version = e.version_latest
	rotate = version.get('rotate', 0)
	return {
		'_entity': e,
		'_version':version,
		'code':    e['code'],
		'format':  'imseq',
		'cut_in':  version['source_in'],
		'cut_out': version['source_out'],
		'rotate':  version['rotate'] or 0,
		'source':  version_path.get_path(version),
		'audio': None,
		'audio_offset_frames': 0,
		'hello-get_playlist_from_shotlist': '33jhdfo3'
	}

##		from qshot import api
##		entities = api._fnd('Shot', project_id=entities[0]['project_id'],
##							code = entities[0]['shotnames'].split(','),
##							map_entity=False)
##		entities.fetch_master_versions('shoot')
##		LOG.debug('Fetched %i slates with from database' % len(entities))


def _set_fps(cut, rv_options):
	if 'fps' not in cut:
		try:
			cut['fps'] = cut['_entity']['project']['fps']
		except:
			cut['fps'] = rv_options.get('outfps', constants.FPS_DEFAULT)
	if not cut['fps']:
		cut['fps'] = constants.FPS_DEFAULT

	if cut['fps']==24 \
	 and ('kongsberg' in cut['source'].lower()\
	      or 'olsenbanden' in cut['source'].lower()):
		cut['fps'] = constants.FPS_25

	# Qvisten hack - different frame rates in different sequences on Knerten 4
	# Todo 2020: Support per-shot/version frame rates
	if 'knerten4' in cut['source'].lower() \
	   and 'q066.0' in cut['source'].lower():
		cut['fps'] = constants.FPS_24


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

	if projectname in ('solan2','solan3','hakkebakke'): # dbconfig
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

import socket
def momme_takepath_hack(path):
	path = str(path).replace('\\', '/')
	path = path.replace('G:/My Drive/slates/', '')\
		       .replace('N:/kardemommeby/feature/output/shoot/', '')\
		       .replace('N:/kardemommeby/feature/', '')
	if socket.gethostname().lower().startswith('kr'):
		path = 'G:/My Drive/dragonframe/'+path
	else:
		path = 'N:/kardemommeby/feature/output/shoot/'+path

	return path