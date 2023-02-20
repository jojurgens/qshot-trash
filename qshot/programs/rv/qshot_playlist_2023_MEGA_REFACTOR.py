"""
Mov playback limitations:

Rv sometimes crashes instantly when trying to load movs. Most of the time,
it will work fine again if you just try to load the same movs right away

The timeline shows frame numbers starting at 0 for each shot, rather than
the actual frame numbers

Handles not supported - you must choose image sequence to play playblasts
with handles

Though highly unlikely, there MAY be cases where the mov is older than the
newest image sequence. Normally Qshot will figure out on its own whether
the movie is up to date and fall back to image sequence when it isn't, but
this needs to be testet more
"""

from __future__ import print_function
import qshot
from qshot import api, Path, constants, loggers
from qshot.programs.rv import _AudioPath, _AudioOffset, _SourcePath, _FrameNumber
import qshot.projectpaths.version_path as version_path
from qshot.projectpaths.fix_paths import join_projectdir
import qshot.programs.rv.qshot_playlist_2021 as fuck

LOG = loggers.getLogger(__name__)
DEFAULT_FPS = 24 # dbconfig
PLAY_MOVIES = True

DEPRECATE_ALL_CRAP = True

def get_playlist_from_tasks(tasks, proxy, error_callback=None):
	from qshot.programs.rv.rv import RV_DEFAULTS
	LOG.debug('Extract playlist from %i tasks' % len(tasks))
	# Todo: Get rid of ugly hacks with Qshot 3.5 api
	entity_type = tasks[0]['entity_type']
	from qshot.entities.version import version_helpers

	map_entity = qshot._QGRID_ENTITY
	if entity_type=='Note':
		"""
		SELECT Shot.id
		FROM Note
			INNER JOIN x_Note_Shot AS x_Note_Shot_1 ON Note.id = x_Note_Shot_1.Note_id
			INNER JOIN Shot ON Shot.id = x_Note_Shot_1.Shot_id
		WHERE Note.retired = false
			AND Note.id = 40724
		"""
		import qshot.sql.model as m
		shotquery = m.Note.query(m.Shot.id).join(m.Shot, m.Note.shots)\
		                                   .filter(m.Note.id==tasks[0]['id'])
		shot_ids = [t[0] for t in shotquery.all()]
	else:
		shot_ids = [t['shot_id'] for t in tasks if t['shot_id']]
##		shots =
##		notequery = m.Note.query( joinedload=['tasks']).filter(m.Note.id==tasks[0]['id'])
##		notequery = m.Note.query( joinedload=['shots']).filter(m.Note.id==tasks[0]['id'])
##		querystr = ('SELECT Task_1.id FROM Note'
##					' LEFT OUTER JOIN (x_Note_Task AS x_Note_Task_1'
##					' INNER JOIN Task AS Task_1 ON Task_1.id = x_Note_Task_1.Task_id) ON Note.id = x_Note_Task_1.Note_id'
##					' WHERE  Note.id = %i') % tasks[0]['id']
##		task_ids = api.execute_query(querystr)
##		tasks = api.find('Task', id=task_ids[0]['id'])
##		#import qshot.sql.model as m
##		#note = m.Note.query( joinedload=['tasks']).filter(m.Note.id==tasks[0]['id'])
##		#						  )
##		##shot = shots.shots[0]
##		#tasks = note.tasks
##		#shot.versions
##		#shot = shot.extract()
##	else:
	map_entity = qshot._QGRID_ENTITY
	qshot._QGRID_ENTITY = True
	#shot_ids = [t['shot_id'] for t in tasks if t['shot_id']]
	shotlist = api.find('Shot', id=shot_ids)                                      # type: api.ShotList
	shotlist.fetch_tasks()                                                        # type: api.TaskList
	shotlist.fetch_versions()                                                     # type: api.VersionList
##		shots = qshot.api.find_by_id('Shot',
##		                             shot_ids, ['versions','tasks'], True)
	shots = {s.id: s for s in shotlist} # type: dict[int, api.ShotEntity]
	del shotlist
	qshot._QGRID_ENTITY = map_entity

	versions = []
	step = None
	for t in tasks:
		if t.get('link_type', t.get('linked_entity_type'))=='Asset':
			continue
		if entity_type=='Task':
			shot = shots[t['shot_id']]
		else:
			shot = list(shots.values())[0] # only supporting first selected note for now

		#versions_w_matching_step = [v for v in shot['versions'] if v['step']==step]
		step = t['step'].lower()
		if not step:
			if error_callback:
				error_callback('Step not set on selected %s' % entity_type)
			return False

		if step=='light':
			step= 'render'
		if step=='cache_previz':
			qshot.KARDEMOMMEBY + ' hack'
			step= 'previz'
		all_versions = shot[qshot.RELX+'versions']._raw
		latest_version = version_helpers.get_latest_version(step, all_versions,
		                                                    master_only=True)
		if not latest_version and step=='render':
			# Master not being set on renders
			latest_version = version_helpers.get_latest_version(step, all_versions,
			                                                    master_only=False)

		if latest_version:
			latest_version.set_relationship_attr('shot', shot)
			latest_version['TASK'] = t # todo: link versions and tasks?
			versions.append(latest_version)
		else:
			try:
				print('No matching version found for task ' + t['code'])
			except UnicodeDecodeError:
				print('No matching version found for task %i' % t['id'])
	if not versions:
		if error_callback:
			error_callback('Could not find any versions for pipeline step %s' % (str(step).capitalize()))
		return False

	playlist = []
	for v in versions:
		if v['audio']:
			audio = _AudioPath(v['audio'], 'aud-v')
			audio_offset = v['audio_offset']
		elif v.get('shot'):
			audio = _AudioPath(v['shot']['audio'], 'aud-s')
			audio_offset = v['shot']['audio_offset'] or 0
			audio_offset = audio_offset - (v['shot']['cut_in']-v['source_in'])
		else:
			audio, audio_offset = _AudioPath('', 'gegege'), None

		entry = {
		    '_entity': v['shot'],
		    '_version': v,
		    'code': v['shot']['code'],
		    'cut_in': _FrameNumber(v['source_in'], 'v.source_in'),
		    'cut_out': _FrameNumber(v['source_out'], 'v.source_out'),
		    'source': _SourcePath(v['path_proxy'], 'get_playlist_from_tasks-version'),
		    'audio': audio,
		    'rotate': v['rotate'],
		    'audio_offset_frames': audio_offset,
		    'hello-2sd2': '23-dmk'}

		_set_fps(entry, RV_DEFAULTS)
		#if v['step'] == 'shoot':
		#	entry = _hq_take_highquality_hack(None, entry) - PlayList._take_highquality_hack

		playlist.append(entry)
	return playlist


def get_playlist_from_shotlist(entities, options):
	"""Extracts Rv playlist data from a list of Shot or Version entities"""
	OPTIONS = options
	entity_type = entities[0]['entity_type']

	# --------------------------------------------------------------------------
	if entity_type=='Slate':
		entities = _get_slate_versions(entities)

	elif any([e['entity_type']=='Take' for e in entities]):
		playback_shots = _add_take(entities, OPTIONS)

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
			version = e['version_latest']

			if version in (None, 'deferred_load'):
				continue
			"""

			if version['blast_version']==66:
				idiotic_hack = fuck.get_rid_of_stupid_aanerud_crap(e, e['version_latest'], OPTIONS)
				if idiotic_hack:
					if DEPRECATE_ALL_CRAP:
						qshot.RAISE_HELL('DEPRECATE_CRAP')
					playback_shots.append(idiotic_hack)
					continue
			"""
			if 1:
				# *****************************************************************

				# I'm, relatively certain that add_shot_2021 is used when playling
				# cache_anim and blasts, while the older add_shot is used or renders,
				# comp etc
				if version['step'] == 'cache_anim':
					# Special hack for cache anim, since (almost) they all have handles
					if (version['source_in'] == e['cut_in'] - 2
						and version['source_out'] == e['cut_out'] + 2):
						version = version.copy()
						version['head'] = version['tail'] = 2
						version['source_in']  += 2
						version['source_out'] -= 2
						cut = fuck.add_shot_2021(e, version, OPTIONS)
						if cut:
							playback_shots.append(cut)
							continue
				else:
					FRAMERANGE_2021 = version.get('blast_version')==1
					if FRAMERANGE_2021:
						cut = fuck.add_shot_2021(e, version, OPTIONS)
						if cut:
							playback_shots.append(cut)
							continue

				_add_shot(playback_shots, entities, e, OPTIONS)

		elif entity_type == 'Version':
			_add_version(playback_shots, e, OPTIONS)

		elif entity_type == constants.PLAYLIST_PAGETYPE: # constants.PLAYLIST_PAGETYPE
			_add_cutitem(e, entity_type, playback_shots, OPTIONS)

		elif entity_type=='Slate':
			x = _add_slate(e)
			playback_shots.append(x)

		else:
			raise NotImplementedError(entity_type)

	OPTIONS.pop('playback_format', None)
##	OPTIONS.pop('rvpush', None) # cleanup
	OPTIONS = dict((str(k), v) for k,v in OPTIONS.items())

	# final fixes - these may belong in different places
	for cut in playback_shots:
		cut['fps'] = _set_fps(cut, OPTIONS)
		if cut['audio']:
			if ':' not in cut['audio'] and not cut['audio'].replace('\\', '/').startswith('//'):
				# same as above?
				cut['audio'] = _AudioPath((cut['_entity']['project']['path_root']\
				                           + '/' + cut['audio']), 'audio-4')

	if OPTIONS['play_mov_2022']:
		_use_movs(playback_shots)
	return OPTIONS, playback_shots

def _use_movs(playlist):
	import qshot.projectpaths.version_path as vp
	replaced = []
	for entry in playlist:
		version = entry['_version']
		if version['date_dnxhd'] and version['newest']:
			if version['date_dnxhd'] > version['newest']:
				movpath = vp.movie_path(version)
				if movpath.exists():
					entry['source']  = _SourcePath(movpath, 'replaced imseq with mov')
					entry['audio']   = _AudioPath('', 'replaced imseq with mov')
					entry['audio']   = _AudioOffset(0, 'replaced imseq with mov')
					entry['cut_in']  = _FrameNumber(0, 'replaced imseq with mov')
					entry['cut_out'] = _FrameNumber(version['length'], 'replaced imseq with mov')
					replaced.append(entry)
	return replaced


def _add_shot(playback_shots, entities, e, OPTIONS):
	# I'm, relatively certain that add_shot_2021 is used when playling
	# cache_anim and blasts, while the older add_shot is used or renders,
	# comp etc
	# ToDo: Merge this crap. Merge add_shot() and add_version()

	import qshot
	if OPTIONS.get('skip_omit') and e['status']=='omt':
		# Skip shots whose status has been set to Omit
		return

	"""
	source = _SourcePath('', '_add_shot')
	play_movie = False
	"""
	version = e.get('version_latest', {})
	play_movie = version['_filetypes'].lower() in ('mp4', 'mov', 'm4v', 'avi')

	"""
	# Get the audio path and the default offset from shot data.
	audio = _AudioPath(e['audio'] or '', 'shot-audio')
	audio_offset = _AudioOffset(e['audio_offset'] or 0, 'shot-audio')
	if audio and ':' not in audio and not audio.startswith('//'):
		# Cheap fix for project-relative paths
		audio = _AudioPath('%s/%s' % (e['project']['path_root'], audio), 'audio-2')
	"""
	no_handles = False

	if not version or version=='deferred_load':
		playback_shots.append(_add_placeholder(e))
		return
	"""
	# Undoing the stupid decision to use mov for maya blasts.
	# Most Maya movs on Momme have been converted back to img seqs,
	# and we'll play those instead
	# TODO: Maybe export wavs from these old movs as well, for a better
	# chance to have the audio in sync
	NO_MORE_STUPID_MAYAMOVS = version['blast_version'] == -1 and OPTIONS['no_more_stupid_mayamovs']
	"""
	# -------------------------------------------------------------------------

	# GET IN/OUT
	ANOTHER_FUCKING_BUG_FUCK_FUCK_FUCK = False
	if (version['step'].startswith('animatic') \
	   and ((version['projectname'] in ('elias','knerten4','kutoppen',
	                                    'nsb_app_2017','solan','heltsuper')\
			or version['_filetypes'].lower() in ('mp4','mov','m4v','avi')))):
		# With some versions we want to use the version frame numbers,
		# not the shot frame numbers. Need a better system for deciding this
		no_handles = True
		audio = _AudioPath('', 'animatic')
		audio_offset = _AudioOffset(0, 'animatic')
		cut_in, cut_out = (_FrameNumber(version['source_in'], 'version.source_in (animatic or mov)'),
						   _FrameNumber(version['source_out'], 'version.source_out (animatic or mov)'))
		ANOTHER_FUCKING_BUG_FUCK_FUCK_FUCK = True

	elif (version['projectname']==qshot.KARDEMOMMEBY and version['step'] == 'shoot'
		  or version['projectname']=='solan' # hack for Todor, december 2016
	      or (version['projectname']=='knerten5'
	          and version['step'] in ('shoot', 'track', 'layout'))
	      ):
		cut_in, cut_out = (_FrameNumber(version['source_in'], 'version.source_in'),
						   _FrameNumber(version['source_out'], 'version.source_out'))
		no_handles = True
	"""
	else:
		if version['_filetypes'] and not NO_MORE_STUPID_MAYAMOVS:
			# Ugly temp hack to minimze changes in this release!
			## A normal version will have the image sequence path in path_base, and
			## then the alternative mov path in path_movie. Unfortunately, due to
			## being generally incompetent in the spring of 2021, we put the mov
			## path on path_base for playblast versions that have no image sequence.
			if (version['_filetypes'] == 'mov'
			    and not OPTIONS['prioritize_mov']
			    and (version['path_base']==''
			         or version['path_base'].lower().endswith('mov'))):
				if DEPRECATE_ALL_CRAP:
					qshot.RAISE_HELL('DEPRECATE_CRAP')
				cut_in, cut_out = (_FrameNumber(0, 'silly mov hack shit - start'),
				                   _FrameNumber(version['length'], 'silly mov hack shit - end'))
			else:
				cut_in, cut_out = (_FrameNumber(e['cut_in'], 'Shot.cut_in'),
				                   _FrameNumber(e['cut_out'], 'Shot.cut_out'))
		"""
	# Another ugly hack, to make Julija happy
	if (version['projectname'] == 'heltsuper'
	    and version['step'] in ('anim2d', 'vfx')
	    and version['source_in']==0):
		cut_in, cut_out = version['source_in'], version['source_out']

	# -------------------------------------------------------------------------
	# GET SOURCE
	if version['step'] == 'shoot' \
		 and version['project']['code'] not in ('knerten4', 'knerten5',
												qshot.KARDEMOMMEBY, 'momme'): # dbconfig
		# another filthy solan hack
		import qshot.sm.takepaths as tpaths
		takepath = Path(version['path_proxy']).parent.parent
		takedata = tpaths.resolve_takedata_from_path(takepath)
		paths = tpaths.get_paths(**takedata)

		source = paths['frame_hq'].replace('.%s', '.jpg')
		source = _SourcePath(source, '_add_shot > shoot')

		# We need to fetch frame numbers from the corresponding takes in order
		# to get the correct in/out with head/tail whuicjh will mean hitting the
		# database . This is just for the old Grini movies, so we' deal with
		# that later and use the version frame numbers for now...
		cut_in  =  _FrameNumber(version['source_in'], 'Version.source_in (take)')
		cut_out =_FrameNumber(version['source_out'], 'Version.source_in (take)')
		audio = _AudioPath(e['audio'], 'shot audio on take')
		audio_offset = _AudioOffset(10, 'fingers crossed')

	elif OPTIONS['format']=='fullres':
		source = _SourcePath(version['path_fullres'], '_add_shot > fullres')

	elif play_movie:
		source = _SourcePath(version['path_proxy'], '_add_shot > movie') # path_base
		if not ANOTHER_FUCKING_BUG_FUCK_FUCK_FUCK:
			# Most movies play from 0, except aimatics
			cut_in, cut_out = (_FrameNumber(0, 'zero with head'),
		                       _FrameNumber(version['length'], 'version length with tail, o my'))
			# Audio offset set in preferences - used at Q when playing on TV where audio goes out of sync
			audio = _AudioPath('', 'mov, no wav')
		audio_offset = _AudioOffset(0, 'mov, no wav')
	else:
		source = _SourcePath(version['path_proxy'], '_add_shot > path_proxy')
		audio = _AudioPath(e['audio'] or '', 'shot audio')
		audio_offset = _AudioOffset(e['audio_offset'] or 0 + OPTIONS['audio_offset'],
		                            'shot audio w offset')
		cut_in, cut_out = (_FrameNumber(e['cut_in'], 'Shot.cut_in'),
		                   _FrameNumber(e['cut_out'], 'Shot.cut_out'))
	"""
		#date_mov = version['movie_date']
		#date_dnx = version['date_dnxhd']
		#date_proxy = version['date_proxy']
		##if ((version['newest'] and version['movie_date'])
		##    and (version['movie_date'] > version['newest'])):
		##	if 'maya' in version['path_movie']:
		##		mov_newer = True
		##else:
		#if version['date_dnxhd'] and version['date_proxy']:
		#	if version['date_dnxhd'] > version['date_proxy']
		if NO_MORE_STUPID_MAYAMOVS:
			source, cut_in, cut_out = fuck._replace_stupid_mayamovs(e, version)
		else:
			mov_newer = ((version['newest'] and version['movie_date'])
				         and (version['movie_date'] >= version['newest']))
			prio_mov = OPTIONS['prioritize_mov'] and mov_newer
			fucking_mov_after_all = (version['path_base'].endswith('mov')
				                     or version['path_proxy'].endswith('mov'))
			if (fucking_mov_after_all
				or (version['path_movie']
				    and (prio_mov or not version['path_proxy']))):

				if DEPRECATE_ALL_CRAP and 'animatic' not in version['step']:
					# ANIMATIC PLAYBACK STILL SUPPORTED, BUT REST OF THIS
					# SHOULD BE REMOVED OR AT LEAST SIMPLIFIED
					qshot.RAISE_HELL('DEPRECATE_CRAP')

				#force_imgseq = False
				if version['path_proxy']:
					# If both imseq and movie on version, check date on both and use newest.
					# This is just a temp fix while we're switching from img seq to mov based playback
					if not version_path._mov_is_newer(version):
						force_imgseq = True

				#if force_imgseq:
				#	source = _SourcePath(version['path_proxy'], '_add_shot > movie, but imgseq is newer')
				#else:
				source = _SourcePath(version['path_movie_resolved'], '_add_shot > movie')
				play_movie = True
				if not ANOTHER_FUCKING_BUG_FUCK_FUCK_FUCK:
					cut_in, cut_out = (_FrameNumber(0, 'zero with head'),
						               _FrameNumber(version['length'], 'version length with tail, o my'))

			else:
				source = _SourcePath(version['path_proxy'], '_add_shot > path_proxy')
		"""

	"""
	if source.endswith('mov'):
		audio = _AudioOffset(0, 'Deleted fucking audio fuck fuck fuck')
		audio_offset = _AudioOffset(0, 'Deleted fucking audio offset fuck fuck fuck')
	elif OPTIONS['audio_offset'] and not play_movie:
		# Audio offset set in preferences - used at Q when playing on TV where audio goes out of sync
		audio_offset += _AudioOffset(audio_offset + OPTIONS['audio_offset'],
									 audio_offset._hello + 'apply offset')
	"""

	# -------------------------------------------------------------------------
	# APPLY HANDLES
	if (not no_handles
		and not (version['projectname']=='knerten5'
				 and version['step'] in ('shoot', 'track', 'layout'))):

		w_handles = \
			_set_handles(e, version, OPTIONS,
						 cut_in, cut_out, version['head'], version['tail'],
						 #e['play_in'], e['play_out'],
						 audio_offset,
						 single_cut = len(entities)==1)
		if w_handles[0] != cut_in: # type: ignore
			cut_in = w_handles[0]
		if w_handles[1] != cut_out: # type: ignore
			cut_out = w_handles[1]
		if w_handles[2] != audio_offset:
			audio_offset = w_handles[2]
	# -------------------------------------------------------------------------
	if audio and ':' not in audio and not audio.startswith('//'):
		# Cheap fix for project-relative paths
		audio = _AudioPath('%s/%s' % (e['project']['path_root'], audio), 'audio-2')

	playback_shots.append({
		'_entity': e,
		'_version':version,
		'code':    e['code'],
		'format':  'imseq',
		'cut_in':  cut_in,
		'cut_out': cut_out,
		'rotate':  version.get('rotate', 0),
		'source':  source,
		'hello-get_playlist_from'+'_shotlist': 'ddje9ejk'
	})
	if not play_movie:
		playback_shots[-1].update({
			'audio':   audio,
			'audio_offset_frames': audio_offset
		})
	else:
		playback_shots[-1].update({
			'audio':   _AudioPath('', 'playing-movie'),
			'audio_offset_frames': _AudioOffset(0, 'playing-movie')
		})

	playback_shots[-1]

def _add_version(playback_shots,  # type: list
                 version, # type: dict | api.VersionEntity
                 OPTIONS  # type: dict
                 ):
	# ToDo: Merge add_shot() and add_version()
	"""
		source, audio, audio_offset_frames = None, None, 0

	if version['blast_version']==66:
		idiotic_hack = fuck.get_rid_of_stupid_aanerud_crap(None, version, OPTIONS)
		if idiotic_hack:
			if DEPRECATE_ALL_CRAP:
				qshot.RAISE_HELL('DEPRECATE_CRAP')
			playback_shots.append(idiotic_hack)
			return

	play_movie = False
	"""

	play_movie = version['path_proxy'].endswith('mov')

	if OPTIONS['format']=='fullres':
		pass #source = _SourcePath(version['path_fullres'], '_add_shot > fullres')

		"""
	elif not DEPRECATE_ALL_CRAP and version['path_movie'] and OPTIONS['prioritize_mov']:
		# This is the same code as in _add_shot - we'll merge it once both are stable
		if version['path_proxy']:
			# If both imseq and movie on version, check date on both and play newest.
			# This is just a temp fix while we're switching from img seq to mov based playback
			mov = Path(version['path_movie_resolved'])
			img = Path(version['path_proxy'])
			try:
				if sorted(version['_filetypes'].split(',')) == [u'exr', u'mov']:
					# Seems path_proxy is set to the exr path if no proxy actually
					# exists, so need to get dates on those when comparing to movie date
					imgfiles = img.parent.files(['*.exr'])
				else:
					imgfiles = img.parent.files(['*.jpg', '*png'])
			except:
				imgfiles = []
			if imgfiles:
				newest = max([img.modified().datetime for img in imgfiles])
				if newest < mov.modified().datetime:
					# mov is newer, so we'll play that
					play_movie = True
			else:
				play_movie = True
		else:
			# No imseq on version, so play movie
			play_movie = True
		"""
	if play_movie:
		source = _SourcePath(version['path_proxy'], '_add_shot > movie')
		audio = _AudioPath('', 'No fucking audio fuck fuck fuck')
		audio_offset = _AudioOffset(0, 'No fucking audio offset fuck fuck fuck')
		cut_in, cut_out = (_FrameNumber(0, 'version:zero with head'),
		                   _FrameNumber(version['length'], 'version: length with tail, o my'))

		# this is used on shot for animatic. Need it here?
		##	cut_in, cut_out = (_FrameNumber(0, 'zero with head'),
		##                       _FrameNumber(version['length'], 'version length with tail, o my'))
		"""
		if DEPRECATE_ALL_CRAP:
			qshot.RAISE_HELL('DEPRECATE_CRAP')
		source = _SourcePath(version['path_movie_resolved'],
		                     '_add_version > movie')
		if version['step'] not in ('previz', 'layout', 'block', 'anim'):
			# Temp hack: Maya blasts already have audio
			audio = _AudioPath(version['audio'] or '', 'version-audio1')
			audio_offset = _AudioOffset(version['audio_offset'] or 0, 'version-audio2')
		cut_in, cut_out = (_FrameNumber(0, 'version:zero with head'),
		                   _FrameNumber(version['length'], 'version: length with tail, o my'))
		"""

	else:
		source = _SourcePath((version['path_fullres']
								if OPTIONS['format']=='fullres'
								else version['path_proxy']), '_add_version > ingseq')
		"""
		if source[-3:] in ('mp4', 'avi', 'mov'):
			if DEPRECATE_ALL_CRAP and 'animatic' not in version['step'].lower():
				qshot.RAISE_HELL('DEPRECATE_CRAP')
			cut_in, cut_out = (_FrameNumber(0, 'version:zero with head fuck this shits'),
				               _FrameNumber(version['length'], 'version: length with tail, fuck this shits'))
			audio = _AudioOffset(0, 'No fucking audio fuck fuck fuck')
			audio_offset = _AudioOffset(0, 'No fucking audio offset fuck fuck fuck')
		else:
		"""
		audio = _AudioPath(version['audio'] or '', 'version-audio2')
		audio_offset = _AudioOffset(version['audio_offset'] or 0, 'version-audio2')
		cut_in, cut_out = (_FrameNumber(version['source_in'], 'version:source_in'),
		                   _FrameNumber(version['source_out'], 'version:source_out'))

		"""
		if source[-3:] in ('mp4', 'avi', 'mov'):
			if DEPRECATE_ALL_CRAP and 'animatic' not in version['step'].lower():
				qshot.RAISE_HELL('DEPRECATE_CRAP')
			cut_in, cut_out = (_FrameNumber(0, 'version:zero with head fuck this shits'),
							   _FrameNumber(version['length'], 'version: length with tail, fuck this shits'))
			audio = _AudioOffset(0, 'No fucking audio fuck fuck fuck')
			audio_offset = _AudioOffset(0, 'No fucking audio offset fuck fuck fuck')
		"""

	playback_shots.append({
	    '_entity': version,
	    '_version':version,
	    'code':    version['code'],
	    'cut_in':  cut_in,
	    'cut_out': cut_out,
	    'source':  source,
	    'audio':   audio,
	    'audio_offset_frames': audio_offset,
	    'hello-2sd2': '23-dmk'
	})


def _add_take(entities, OPTIONS):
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
		    'rotate':  v.get('rotate'),
		    'source':  _SourcePath(v._path2022(), '_add_take > v.pathXX'),
		    'audio':   _AudioPath(take.audio, 'take'),
		    # todo 2014-06-13: cleanup audio_offset
		    # todo 2020-08-29: maybe it's time to cleanup audio_offset now
		    'audio_offset_frames': audio_offset_hack,
		    'hello-2sd2': '234122mk'
		})
		_set_fps(playback_shots[-1], OPTIONS) ## [t['fps'] for t in playback_shots]
	return playback_shots

def _add_cutitem(e, PAGE_TYPE, playback_shots, OPTIONS):
	_add_version(playback_shots, e['version'], OPTIONS)

##	playback_shots.append({
##	    #w'_entity': e,
##	    #'_version':e['version'],
##	    'entity_type': PAGE_TYPE,
##	    'code':    e['code'],
##	    'cut_in':  e['cut_in'],
##	    'cut_out': e['cut_out'],
##	    'source':  _SourcePath(e['version']['path_proxy'], '_add_cutitem'),
##	    'audio':   e['audio'] or e['audio'],
##	    'audio_offset_frames': e['audio_offset'],
##	    'hello-2sd2': '98292e8'
##	})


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
	##cut_in  = e['play_in']  or e['cut_in']
	##cut_out = e['play_out'] or e['cut_out']
	cut_in  = e['cut_in']
	cut_out = e['cut_out']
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
        'source':  _SourcePath(e['code'], 'placeholder'),
        'audio': _AudioPath('', 'placeholder'),
		'audio_offset_frames': _AudioOffset(0, 'placeholder'),
        'hello-get_playlist_from'+'_shotlist': '34e34'}

def _get_slate_versions(entities):
	from qshot.sql import model as m
	takequery = m.Take.query(joined_load=['versions'])\
			     .join(m.Slate)\
			     .filter(m.Slate.id.in_([e['id'] for e in entities]))
	takes = takequery.all()                                                    # type: list[m.Take]
	if len(entities)==1:
		# Play all takes in slate, with beauty first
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
		main_take_per_slate = dict((e['id'], None) for e in entities)                 # type: dict[int, m.Take]
		playback_order = [e['id'] for e in entities]

		slates_w_no_takes = []
		for i, slate in enumerate(entities):
			slate_id = slate['id']
			takes = m.Take.find(m.Take.slate_id==slate_id,
								joined_load=['versions'])
			for t in takes:
				if not main_take_per_slate[slate_id]:
					dummy_take = [t for t in takes
								  if 'dummy' in t.layer.lower()
								  and t.status!='rej'
								  and t.versions]
					if dummy_take:
						main_take_per_slate[t.slate_id] = dummy_take[-1]
					else:
						beauty_takes = [t for t in takes
										if 'beauty' in t.layer.lower()
										and t.status!='rej'
										and t.versions]
						if beauty_takes:
							main_take_per_slate[t.slate_id] = beauty_takes[-1]
						else:
							any_takes = [t for t in takes
										 if t.status!='rej'
										 and t.versions]
							if any_takes:
								main_take_per_slate[t.slate_id] = any_takes[0]
			if main_take_per_slate[slate_id]:
				main_take_per_slate[slate_id]._PLAYBACK_ORDER = i  # type: ignore

		# Make sure each take we're gonna play has a version.
		# We'll use shot versions (usually animatic) for the rest
		slates_w_no_takes = []
		entities2 = []
		for slate_id, take in main_take_per_slate.items():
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
			slates = m.Slate.find(m.Slate.id.in_(slates_w_no_takes),
                                  joined_load=['shots']) # type: list[m.Slate]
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
		'hello-get_playlist_from'+'_shotlist': '33jhdfo3'
	}


def _set_fps(cut, rv_options):
	if 'fps' not in cut:
		try:
			cut['fps'] = cut['_entity']['project']['fps']
		except:
			cut['fps'] = rv_options.get('outfps', constants.FPS_DEFAULT)
	if not cut['fps']:
		cut['fps'] = constants.FPS_DEFAULT


def _set_handles(shot, version, options,
                 cut_in, cut_out, head, tail, # play_in, play_oute
                 audio_offset, single_cut=False):
	##print(("_set_handles({shot[code]}, {version[code]}, "
	##       #" {{'playback_range': {options[playback_range]}, 'handle_length': {options[handle_length]} -- }},"
	##       " options, cut_in={cut_in}, cut_out={cut_out}, play_in={play_in}, play_out={play_out},"
	##       " audio_offset={audio_offset}, single_cut={single_cut})\n"
	##       "# play_range=options[playback_range]").format(**locals()))

	projectname, step = version['projectname'], version['step']
	play_range = options['playback_range'].get(projectname)


	if projectname in ('solan2', 'solan3', 'hakkebakke'): # dbconfig
		# This is just for the Grini movies.
		# Too much hassle - just play the whole range
		"""
		return _set_handles_sm(play_range, single_cut, version, shot, audio_offset)
		"""
		return cut_in, cut_out, audio_offset

	if play_range == 'all':
		play_range == 'cut' # fuck off
		#head = cut_in - version['source_in']
		#cut_in, cut_out = (_FrameNumber(version['source_in'], 'poww39ud'),
		#				   _FrameNumber(version['source_out'], 'w39w228'))
		#audio_offset -= _AudioOffset(head, '_set_handles 2 (all)')

	if play_range == 'handles':
		if (head, tail) != (None, None):
			# New style 2021: Handles are explicitely stored on version
			# DISABLED. IMNCOMPATIBLE WITH NEW SYSTEM!!!
			audio_offset = _AudioOffset(audio_offset - head, '_set_handles (handles')
			cut_in = _FrameNumber(cut_in, 'w8disjdh')
			cut_out += _FrameNumber(cut_out, '2309sd18')
		else:
			if projectname in options['handle_length']:
				handles = options['handle_length'][projectname]['default']
			else:
				handles = options['handle_length']['default']

			audio_offset -= cut_in - version['source_in'] # i THINK this works
			audio_offset = _AudioOffset(audio_offset, '_set_handles (handles, old style)')
			cut_in = _FrameNumber(cut_in - 2, 'w8disjdh')
			cut_out = _FrameNumber(cut_out + handles[1], '2309sd18')
	else:
		# Old system did ot have head/tail data - we'd just assume that the diff
		# between version in/out and shot in/out would be the handles.
		if not head	and not tail and cut_in and version['source_in']:
			# version may have handles, but the audio does not.
			# When playing WITH handles.... or without? Oh god
			# Offset audio when version has different frame range than shot
			head = cut_in - version['source_in']
			#audio_offset -= (cut_in - version['source_in'])
			audio_offset = _AudioOffset(audio_offset - head, '_set_handles (in/out)')

		# Disabled old way of handling handles (hah) - head/tail have barely been
		# used up until today, and the old way is incompatoble with the new system
		elif head:
			# fuck this:
			##cut_in  = _FrameNumber(cut_in + head + 1, 'no head')
			##cut_out = _FrameNumber(cut_out - tail, 'no tail')
			audio_offset = head * -1

##	print 'HANDLES', version['code']
##	print '     orig:', orig_cut_in, orig_cut_out, orig_audio_offset
##	print '      new:', cut_in, cut_out, audio_offset
##	print '     diff:', cut_in-orig_cut_in, cut_out-orig_cut_out, orig_audio_offset-audio_offset
	return cut_in, cut_out, audio_offset

# This is just for the Grini movies. Too much hassle - just play the whole range
"""
def _set_handles_sm(play_range, single_cut, version, shot, audio_offset):
	# stop motion playback hack
	if play_range == 'handles':
		# screw handles - it's just a 4+4 frame diff with whole range,
		# and supporting it makes everything much more difficult
		play_range = 'all'

	if play_range == 'all' or (single_cut and play_range != 'handles'):
		cut_in, cut_out = (_FrameNumber(version['source_in'], 'slkslkd'),
						   _FrameNumber(version['source_out'], 'ow3isd'))
		if audio_offset == 10:
			audio_offset = _AudioOffset(0, '_set_handles 1')

	elif version['step']!='animatic':
		##if play_in:
		##	cut_in = _FrameNumber(play_in, 'wdd2d2d')
		##else:
		##	cut_in = _FrameNumber(version['source_in'] + 10, '523y23yy')
            ##
		##if play_out:
		##	cut_out = _FrameNumber(play_out, '930djsl0i8')
		##else:
		cut_out = (version['source_in'] + 10) + shot['cut_duration']
		cut_out -= 1 # carl was right, i was wrong
		cut_out = _FrameNumber(cut_out, '2309diusd')

	return cut_in, cut_out, audio_offset
	return play_range, cut_in, audio_offset
"""