import sys, os
from random import randint

import qshot
BETA = qshot.__version__.startswith('3')

import qshot.scratch
import qshot.config as CONFIG
if BETA:
	import qshot.api as api
import qconfig.environment as qenv
from qshot.lib.qpath import Path
from qshot.lib.dicts import sdict
import qshot.lib.qrender_util as util
from qshot.config import FEATURE, COMMERCIAL
import qshot.loggers

IN_OUT_REFACTOR = True
if IN_OUT_REFACTOR:
	import qshot.programs.rv.qshot_playlist as qshot_playlist

PLAY_QUICKTIME_HACK = qshot.HOSTNAME in ('virtuell01',) # 2016-01-12 13:33:20

# blahrggh - move to global
RV_DEFAULTS = {
    'outfps': 24,
    'outgamma': 0.8,
    'rthreads': 6,
    'quality': 0.9,
    'codec': 'avc1'
}
def get_playlist_from_tasks(tasks, proxy, error_callback=None):
	entity_type = tasks[0]['entity_type']
	from qshot.entities.version import version
	if entity_type=='Note':
		# just query notes here to get to shot. Horrible crap hack
		import qshot.sql.model as m
		shots = m.Note.find_one(m.Note.id==tasks[0]['id'],
		                        joinedload=['shots'])
		shot = shots.shots[0]
		shot.tasks
		shot.versions
		shot = shot.extract()
	else:
		shot_ids = [t['shot_id'] for t in tasks if t['shot_id']]
		import qshot.api.FUCKFAIL
##		shots = qshot.api.find_by_id('Shot',
##		                             shot_ids, ['versions','tasks'], True)
		shots = dict((s['id'], s) for s in shots)

	versions = []
	for t in tasks:
		if t.get('link_type', t.get('linked_entity_type'))=='Asset':
			continue
		if entity_type=='Task':
			shot = shots[t['shot_id']]

		#versions_w_matching_step = [v for v in shot['versions'] if v['step']==step]
		step = t['step'] # 2.3
		if not step:
			if error_callback:
				error_callback('Step not set on selected %s' % entity_type)
			return False

		if step=='light':
			step= 'render'
		latest_version = version.get_latest_version(step, shot['versions'],
		                                            master_only=True)

		if latest_version:
			latest_version['shot'] = shot
			latest_version['TASK'] = t # todo: link versions and tasks?
			versions.append(latest_version)
		else:
			try:
				print 'No matching version found for task', t['code']
			except UnicodeDecodeError:
				print 'No matching version found for task', t['id']
	if not versions:
		if error_callback:
			error_callback('Could not find any versions for pipeline step %s' % (step.capitalize()))
		return False

	playlist = []
	for v in versions:
		if v['audio']:
			audio = v['audio']
			audio_offset = v['audio_offset']
		elif v.get('shot'):
			audio = v['shot']['audio']
			audio_offset = v['shot']['audio_offset'] or 0
			audio_offset = audio_offset - (v['shot']['cut_in']-v['source_in'])
		else:
			audio, audio_offset = None,None

		entry = {
		    '_entity': v['shot'],
		    '_version': v,
		    'code': v['shot']['code'],
		    'cut_in': v['source_in'],
		    'cut_out': v['source_out'],
		    'source': v['path_proxy'],
		    'audio': audio,
		    'rotate': v['rotate'],
		    'audio_offset_frames': audio_offset,
		    'hello-2sd2': '23-dmk'}

		if v['step'] == 'shoot':
			entry = _hq_take_hack(None, entry)

		playlist.append(entry)

		if PLAY_QUICKTIME_HACK:
			import qshot.projectpaths.projectpaths_new as prpnew
			shot = playlist[0]
			step = shot['_version']['step']
			if step == 'light':
				step = 'render'
			elif step not in ('animatic','block','light','render','comp'):
				step = 'anim'

			ppaths = prpnew.ProjectPaths('odd',
		                                 shot['code'].split('_')[0],
		                                 shot['code'],
		                                 step=step)
			movie_path = ppaths.movie_shot
			print movie_path
			if movie_path.exists():
				movie_path.startfile()
			return None

	return playlist
##
##FITTEBOING = True
##def get_playlist_from_tasks(tasks, proxy):
##	if FITTEBOING:
##		return get_playlist_from_tasks_REFACTOR(tasks, proxy)
##	shot_ids = [t['shot_id'] for t in tasks if t['shot_id']]
##	import qshot.api
##	from qshot.entities.version import version
##
##	shots = qshot.api.find_by_id('Shot', shot_ids, ['versions'], True)
##	shots = dict((s['id'], s) for s in shots)
##
##	versions = []
##	for t in tasks:
##		if t['link_type']=='Asset':
##			continue
##		shot = shots[t['shot_id']]
##		step = t['step']
##
##		#versions_w_matching_step = [v for v in shot['versions'] if v['step']==step]
##		step = t['step'] # 2.3
##		if step=='light':
##			step= 'render'
##		latest_version = version.get_latest_version(step, shot['versions'])
##
##		if latest_version:
##			latest_version['shot'] = shot
##			latest_version['TASK'] = t # todo: link versions and tasks?
##			versions.append(latest_version)
##		else:
##			try:
##				print 'No matching version found for task', t['code']
##			except UnicodeDecodeError:
##				print 'No matching version found for task', t['id']
##
##	return qshot_playlist(versions, proxy)
##
##def get_playlist(entities, proxy):
##	"""Extracts Rv playlist data from a list of Shot or Version entities"""
##	playlist = []
####	options = self.config_global['playback'].copy()
####	if self.page_type == 'Sequence':
####		import qshot.reader2
####		seq_ids = [e['id'] for e in entities]
####		seqnames = [e['code'] for e in entities]
####
####		entities = qshot.reader2.find_shots(
####		    project = self.projectname,
####		    step = 'comp',
####		    seqnames = [e['code'] for e in entities])
##
##	for e in entities:
##		# todo: head/tail (from version)
##		if e['entity_type']=='Shot':
##			entry = DO_SHOT_BANG(e, options)
##			playlist.append(entry)
##
##		elif e['entity_type'] == 'Version':
##			entry = DO_VERSION_BANG(e)
##			playlist.append(entry)
##		else:
##			raise NotImplementedError(self.page_type)
##	return playlist


### used by task playback - BROKEN
### is this ever reached?
##def DO_SHOT_BANG(e, options):
##	source = ''
##	version = e.get('version_latest', {})
##	# RAISE IF NO VERSION
##	audio, audio_offset = e['audio'], e['audio_offset']
##	cut_in, cut_out = e['cut_in'], e['cut_out']
##	if version:
##		if options['format']=='fullres':
##			source = version['path_fullres']
##		else:
##			source = version['path_proxy']
##
##		# audio data *may* be stored on Version. Use that if so; otherwise,
##		# use audio on Shot (if available)
##		if version['audio']:
##			audio, audio_offset = e['audio'], e['audio_offset']
##
##		if e['projectname']=='solan':
##			cut_in, cut_out = version['source_in'],version['source_out']
####			audio, audio_offset = None, None
##
####			# oh dang diggedy - do we use cut_in/cut_out from Shot (If it is set)
####			# OR Version.source_in/out
####			CUTCOCK = (e['cut_in'], e['cut_out'],
####		               version['source_in'],version['source_out'])
##
##	if cut_in == -1 or cut_out == -1: # TODO: where the hell is cut_in set to -1?
##		cut_in, cut_out = None, None # breakpoint
##
##	if audio_offset is None:
##		audio_offset = 0
##	if ':' not in audio:
##		audio
##	audio_offset += options['audio_offset']
##
##	return {
##		'code': e['code'],
##		'cut_in': cut_in,
##		'cut_out': cut_out,
##		'source': source,
##		'audio': audio,
##		'audio_offset_frames': audio_offset,
##		'hello-get_playlist_from_shotlist': 'ddje9ejk'
##	}


# used by task playback - BROKEN
def DO_VERSION_BANG(e, proxy=True):
	if e['audio']:
		audio = e['audio']
		audio_offset = e['audio_offset']
	elif e.get('shot'):
		audio = e['shot']['audio']
		audio_offset = e['shot']['audio_offset'] or 0
		audio_offset = audio_offset - (e['shot']['cut_in']-e['source_in'])
	else:
		audio, audio_offset = None,None
	return {
	    'code': e['shot']['code'],
	    'cut_in': e['source_in'],
	    'cut_out': e['source_out'],
	    'source': e['path_proxy'],
	    'audio': audio,
	    'audio_offset_frames': audio_offset,
	    'hello-2sd2': '23-dmk'
	}


# ------------------------------------------------------------------------------


def get_playlist_from_shotlist(page, entities, step_DEPRECATED='',
                               quicktime_TEMP_HACK=False,
                               PAGE_TYPE=None, STEP=None, OPTIONS=None,
                               STEP_when_called_from_another_script=None):
	"""Extracts Rv playlist data from a list of Shot or Version entities"""
	raise Exception('refactored')
	if IN_OUT_REFACTOR:
		reload(qshot_playlist)
		return qshot_playlist.get_playlist_from_shotlist(**locals())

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
			print 'force date as playback step with sequence'
			STEP = 'date'#self.step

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

	# --------------------------------------------------------------------------
	if any([e['entity_type']=='Take' for e in entities]):
		print 'Quick and dirty play take hack' # 2014-06-13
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
			    # 2014-09-11 dont play aduio
			    'audio':   take.audio,
			    # todo 2014-06-13: cleanup audio_offset
			    'audio_offset_frames': audio_offset_hack,
			    'hello-2sd2': '234122mk'
			})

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
			import qshot
			# odd kristin hack
			if PLAY_QUICKTIME_HACK:
				import qshot.projectpaths.projectpaths_new as prpnew
				shot = entities[0]
				step = shot['version_latest']['step']
				if step == 'light':
					step = 'render'
				elif step not in ('animatic','block','light','render','comp'):
					step = 'anim'

				ppaths = prpnew.ProjectPaths('odd',
				                             shot['seqname'],
				                             shot['code'],
				                             step=step)
				movie_path = ppaths.movie_shot
				print movie_path
				if movie_path.exists():
					movie_path.startfile()
				return None, None

			if quicktime_TEMP_HACK:
				movie = e['thumbnail'].get('movie')
				if movie:
					playback_shots.append({
					    'code': e['code'],
					    'format': 'movie',
					    'source': movie['path'],
					    'hello-get_playlist_from_shotlist': '2315423qwdr'
##					    'cut_in': cut_in,
##					    'cut_out': cut_out,
##					    'audio': audio,
##					    'audio_offset_frames': audio_offset,
					})
				# end PLAY_QUICKTIME_HACK
			else:
				source = ''
				version = e.get('version_latest', {})
				audio, audio_offset = e['audio'], e['audio_offset'] # 2014-10-13 - use audio from shot
				cut_in, cut_out = e['cut_in'], e['cut_out']

				if not version:
					# 2014-09-30 - Add empty cuts when no version - this is godamn failing
					# 2015-08-24 - Goddamn fail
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
					    'hello-get_playlist_from_shotlist': '34e34'
					})
					continue

				if version['step'] == 'animatic' and version['project']['code'] in ('hakkebakke', 'solan2'):
					# PROJECT OVERRIDE
					if version['audio'] == 'x':
						# Goddamn Hakkebakke animatic audio bug on q016.0_s002.0 q016.0_s003.0, q012.0_s002.0
						audio, audio_offset = None, None
					else:
						if version['audio']:
							audio = version['audio']
						if version['audio_offset'] is not None:
							audio_offset = version['audio_offset']

				if version['step'] == 'animatic' and version['project']['code'] == 'hakkebakke':
					print 'hakkebakke animatic rvio hack'
					raise Exception("source = '{path_root}/{path_base}'.format(**version.__dict__)%'mov'")

				elif version['step'] == 'shoot':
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

				if e['projectname']=='solan':
					# PROJECT OVERRIDE
					cut_in, cut_out = version['source_in'],version['source_out']
					source = str(source).replace('\\','/')\
					    .replace('N:/solan', 'C:/QVISTEN/SOLAN')\
					    .replace('n:/solan', 'R:/featUre/SOlAn')

				if cut_in == -1 or cut_out == -1: # TODO: where the hell is cut_in set to -1?
					cut_in, cut_out = None, None # breakpoint

				if audio_offset is None:
					audio_offset = 0
				audio_offset += OPTIONS['audio_offset']

				if 'HANDLES':
					handles = 0
					import qshot.scratch as scratch
					reload(scratch)
					if BETA:
						listlength = (len(entities) if isinstance(entities, list) \
						              else entities.length())
					else:
						listlength = len(entities)

					cut_in, cut_out, audio_offset = \
					    _set_handles(e, version, OPTIONS, cut_in, cut_out, audio_offset,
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
				# end SHOT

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

		elif PAGE_TYPE == 'Cut': # 2.3.7 CutPage
			if e['shotname'] == 'None':
				continue
			playback_shots.append({
			    '_entity': e,
			    '_version':e['version_latest'],
			    'code':    e['shotname'],
			    'cut_in':  e['conform_source_in'],
			    'cut_out': e['conform_source_out'],
			    'source':  e['version_latest']['path_proxy'],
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


	# final fixes - these may belomg in different places
	for cut in playback_shots:
		if cut['audio']:
			if ':' not in cut['audio']:
				cut['audio'] = cut['_entity']['project']['path_root'] + '/' + cut['audio']
	return OPTIONS, playback_shots

def _set_handles(shot, version, options, cut_in, cut_out, audio_offset, single_cut=False):
	orig_cut_in, orig_cut_out, orig_audio_offset = cut_in, cut_out, audio_offset

	projectname, step = version['project']['code'],version['step']
	play_range = options['playback_range'].get(projectname)

	if projectname in ('solan2','hakkebakke'):
		# stop motion playback hack
		if play_range == 'all' or (single_cut and play_range != 'handles'):
			cut_in, cut_out = version['source_in'], version['source_out']
			if audio_offset in (0,10):
				audio_offset = 0
		elif play_range == 'handles':
			cut_in = version['source_in'] + 4
			cut_out = cut_in + shot['cut_duration'] - 4
			cut_out -= 1 # carl was right, i was wrong
		elif version['step']!='animatic':
			# problem with q045.0_s009.0 - different audio_offset on shot
			cut_in = version['source_in'] + 10
			cut_out = cut_in + shot['cut_duration']
			cut_out -= 1 # carl was right, i was wrong
			#print shot['code'], cut_in, cut_out
		return cut_in, cut_out, audio_offset

	if play_range == 'all':
		head = cut_in - version['source_in']
		cut_in, cut_out = version['source_in'], version['source_out']
		audio_offset -= head
	elif play_range == 'handles':
		handles_project = options['handle_length'].get(projectname,
		                                               options['handle_length']['default'])
		#if handles_project:
		handles = handles_project.get(version['step'],
		                              handles_project.get('default'))
		handles = handles[0]

		audio_offset -= cut_in - version['source_in'] # i THINK this works
		cut_in -= handles
		cut_out += handles
	elif cut_in and version['source_in']:
		audio_offset -= (cut_in - version['source_in'])

##	print 'HANDLES', version['code']
##	print '     orig:', orig_cut_in, orig_cut_out, orig_audio_offset
##	print '      new:', cut_in, cut_out, audio_offset
##	print '     diff:', cut_in-orig_cut_in, cut_out-orig_cut_out, orig_audio_offset-audio_offset
	return cut_in, cut_out, audio_offset


# 2.4
if BETA:
	def resolve_version_paths(version, playback_format='proxy'):
		if playback_format=='fullres':
			if 'path_fullres' not in version: # breakppoint 2015-11-16
				# resolve paths and add to each version entry
				import qshot.entities.version.model as versionmodel
				version['path_fullres'] = versionmodel.pathXX(version, True)
			version['source_path'] = version['path_fullres']
		elif playback_format=='proxy':
			if 'path_proxy' not in version:
				# resolve paths and add to each version entry
				import qshot.entities.version.model as versionmodel
				version['path_proxy'] = versionmodel.pathXX(version, False)
			version['source_path'] = version['path_proxy']
		return version
# /2.4
IMSEQ_UNC = False
RVPUSH_TAG = str(randint(1000, 9999))


class RvioCommand(unicode):
	def __new__(self, text, args):
##		HACK SHITFUCK, FIX LATER
##		#prinxt 'rvio command line hack blaaaahhhhrrrgghh'
##		#text = text.replace('"[ "', '[ ').replace(']"', ']').replace('####', '#')
##		#for ext in ('jpg','jpeg','png','tif','tiff','exr','dpx'):
##		#	text = text.replace(ext+'"', ext)
		return unicode.__new__(self, text)
	def __init__(self, cmd, args):
		self.__dict__ = args.copy()
	def __getitem__(self, k):
		return self.__dict__[k]
	def __setitem__(self, k, v):
		self.__dict__[k] = v


class PlayList(sdict):
	__logname = 'rv.PlayList'
	__debug = qshot.loggers.register_logger(__logname).debug

	def __init__(self,
	             INPUT = '',  # [source, in-put, audio, audio_offset, flags]
	             AUDIO = '',  # not in use? single audio file for all movies
	             initial_audio_offset = 0,
	             audio = True,

	             range = '',
	             ##	             outfps = RV_DEFAULTS['outfps'],
	             gaps = 0,

	             ##	             AUDIO_OFFSET = None,
	             ##	             AUDIO_OFFSET_FRAMES = None,
	             ##	             AUDIO_STARTFRAME = None,

	             width = None,
	             height = None,
	             force_size_hack = None,


	             overlay = None,
	             rvio_overlay = False,

	             rvpush_operation = '',
	             rvpush_tag = RVPUSH_TAG,

	             # rvio:
	             OUTPUT = None,
	             #quality = '1',#rvio_defaults.quality,
	             #codec = rvio_defaults.codec,

	             #rthreads = 7,
	             #outgamma = 0.8,

	             frameburn = True,

	             #UGLY = 9898,
	             #audio_only_DEPRECATED = False,

	             #overlay_framenumber = True,
	             **kwargs):
		self.__debug('')

		self.args = locals().copy()
		del(self.args['self'], self.args['kwargs'])
		self.rv_options = kwargs

		for k,v in RV_DEFAULTS.items():
			if k not in self.rv_options:
				self.rv_options[k] = v

# 2014-06-13 dont think this is in use
##		 self.outres = self.get_outres()
##		self.audio_only_DEPRECATED = audio_only_DEPRECATED


	def __setitem__(self, key, value):#x
		self.__dict__[key] = value


	def rvio_command(self, output=None, tempname=True, head=0, tail=0, **kwargs):
		self.__debug('')
		source = self.get_input(head=head, tail=tail, unc=output.endswith('.mov'), rvio=True)
		dest = self.get_output(output, tempname, head=head, tail=tail)

		args = self.rv_options.copy()
		args.update(kwargs)
		args['executable'] = qenv.get_rv(local_first=False, rvio=True, version=32)
##		args['executable'] = r"C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe"

##		if 'wav' in output:
##			name, ext = os.path.splitext(dest)
##			dest = '%s_h%02d_t%02d%s' % (name, head, tail, ext)

##		prinxt 'SOLAN DPX HACK'
##		source = source.replace('[ ','')
##		source = source.replace(' ] ','')
##		source = source.split('"')[1]

##		OH BUT WHAT THE FUCK!
##		source = source.replace('%04d','####')

		#args['source'] = source.replace('.jpg','.dpx').replace('.jpeg','.dpx')
		args['cineon_srgb'] = ('', ' -inlog -outsrgb ')['.dpx' in source.lower()]

		args['source'] = source
		args['output'] = dest
		if args.get('force_size_hack'):
			args['outres'] = ' -resize %i %i ' % args['force_size_hack']
		else:
			args['outres'] = self.set_maximum_size(args)

		# add overlay if maybe
# 3.0 version
		if len(self.args['INPUT']) == 1 and '_entity' in self.args['INPUT'][0]:
			shot = self.args['INPUT'][0]['_entity']
			version = self.args['INPUT'][0]['_version']
			if 'solan2' in shot['projectname']:
				args['overlay'] = self.add_overlay__solan(shot, version)
			elif 'knutsen' in shot['projectname']:
				args['overlay'] = self.add_overlay__knutsen(shot, version)
		else:
			args['overlay'] = ''

# 2.5 version

		if shot.get('rvio_overlay', None):
			self.add_overlay(shot)

		# maybe this is right - not sure
##		if 'knutsen' in shot['projectname']:
##			args['overlay'] = self.add_overlay__knutsen(shot, version)
##		if shot['projectname'] in ('solan2','hakkebakke'):
##			args['overlay'] = self.add_overlay__solan(shot, version)
##		elif shot.get('rvio_overlay'):
##			self.add_overlay(shot)
##		else:
##			args['overlay'] = ''
		args['overlay'] = ''

		cmd = ('"%(executable)s" %(source)s '
		       ' -outfps %(outfps)s '
		       ' -codec "%(codec)s" '
		       ' -quality %(quality)s '
		       ' -outgamma %(outgamma)s '
		       ' -rthreads %(rthreads)s '
		       '%(cineon_srgb)s'
		       '%(outres)s'
		       ' %(overlay)s'
		       ' -v '
		       ' -o "%(output)s"') % args

		cmd = RvioCommand(cmd, args)
##		cmd = cmd.replace('100-280','200-250').replace(r'\sequences\q009.0\shots\comp\q009.0_s013.5_comp_v002',
##		                                               r'\rvio_test')
##		print cmd
##		import subprocess
##		subprocess.Popen(cmd).communicate()
##		return q2duwe
		return cmd

	def set_maximum_size(self, args): # 		width,height = self.rv_options['max_width'], self.rv_options['max_height']
		if self.rv_options['max_width'] or self.rv_options['max_height']:
			widest, tallest = 0, 0
			INPUT = self.args['INPUT']
			for s in INPUT:
				if isinstance(s, dict) and 'info' in s: # huh, info_ I think this is from MovieDrop
					image_width, image_height = s['info']['width'], s['info']['height']
					if image_width > widest:
						widest = image_width
					if image_height > tallest:
						tallest = image_height

			out_width, out_height = 0, 0
			if tallest > self.rv_options['max_height'] and tallest > widest:
				out_height = self.rv_options['max_height']
##				args['outres'] = ' -resize 0 %i ' % self.rv_options['max_height']
			elif widest > self.rv_options['max_width']:
				out_width = self.rv_options['max_width']

				# if height is still larger
				final_height = image_height / (float(image_width) / float(out_width))
				if  final_height > self.rv_options['max_height']:
					out_width = 0
					out_height = self.rv_options['max_height']

##				args['outres'] = ' -resize %i 0 ' % self.rv_options['max_width']
		if out_width and out_height:
			print 'wasnt supposed to be like this'

		if 'solan2' in args['output'] and '_comp.mov' in args['output']:
			# PROJECT OVERRIDE
			# todo: use outres or resize elsewhere?
			print 'Stupid Solan outres fix'
			raise Exception('-resize 1280 720')

##		if not out_width and self.rv_options['max_width']:
##			# bah, force resize shit; wasnt working on solan. Fix later
##			print 'Stupid outres fix'
##			return ' -resize %i 0 ' % self.rv_options['max_width']

		if out_width:
			return ' -resize %i 0 ' % out_width
		if out_height:
			return ' -resize 0 %i ' % out_height

		return ''


##	def get_first_frame(self):
##		first_frame = self.args['INPUT']
##		if isinstance(first_frame, list):
##			result = Path(first_frame[0]['image_sequence'])
##		else:
##			result = Path(first_frame)
##
##		self.__debug("get_first_frame > '%s'" % result)
##		return result

	def get_input(self, quotes=True, head=0, tail=0, video=True, audio=True,
	              unc=False, rvpush=False, rvio=False):
		self.__debug('')
		INPUT = self.args['INPUT']# or self._paths['frame']
		if not isinstance(INPUT, list):
			INPUT = [INPUT]

		# TOTAL SESSION REFACTOR STARTS HERE
##		source = inp.get('source', inp.get('image_sequence'))
		try:
			is_quicktime = any([Path(inp['source']).ext.lower() in ('.mov','.mp4',',mv4')\
			                    for inp in INPUT])
		except:
			is_quicktime = False

		# solan take hack
		for i, entry in enumerate(INPUT):
			version = entry.get('_version',{})
			if not version:
				'movieproc'
				continue
			step = version.get('step')
			if step == 'shoot':
				# bug #89341k - Rv playback hack to work with cutPage shoot versions
				if entry['_entity']['entity_type'] == 'Cut':
					entry['source'] = entry['_version']['path_base']
					entry['source____CUT_AGE_HACKSHIT'] = True
				INPUT[i]= self._take_hack(entry)

		for shot in INPUT:
			# 2015-03-16: Only pass audio as part of input
			if self.args.get('audio') not in (None,'', False, -666):
				raise qshot.ArgumentError('audio')

		if self.use_session():
			import qshot.programs.rv.session as session
			self.cuts = []
			for shot in INPUT:
				self.get_shotstring(shot, -1, head, tail, unc, rvpush=rvpush)
				self.cuts.append(shot)
			sessionfile = session.session(self.cuts, options=self.rv_options, rvio=rvio)
			return sessionfile
		else:
			self.shot_strings = []
			for shot in INPUT:
				shot_string = self.get_shotstring(shot, '', head, tail, unc, rvpush=rvpush)
				self.shot_strings.append(shot_string)
			result = u'  '.join(self.shot_strings)

			self.__debug("get_input > '%s'" % result)
			return result

	def _take_hack(self, entry):
		# SOLAN LOCAL_SHOOTING GENIUS HACK
		# God, Im such a genius. This was so easy it HAS to fail at some point though
		# -- and yes, it did when playing takes directly 2014-09-22
		import qshot.programs.dragon.paths as tpaths
##		for entry in INPUT:
##		entity = entry['_entity']
		takepath = entry['source']
		if '.dgn' in takepath:
			if entry['_entity']['entity_type'] == 'Shot':
				takedata = tpaths.resolve_takedata_from_path(Path(takepath).parent.parent.parent)
			else:
				takedata = tpaths.resolve_takedata_from_path(Path(takepath).parent.parent) # uh

			paths = tpaths.get_paths(**takedata)
			take_version = self.rv_options['take_version']
			if take_version == '5k':
				takepath = paths['frame'].replace('.%s', '.jpg')
			elif take_version == 'raw':
				takepath = paths['frame'].replace('.%s', '.cr2')
			else:
				takepath = paths['frame_hq'].replace('.%s', '.jpg')

			entry['source'] = takepath
		return entry


	def get_shotstring(self, shot, audio_string='', head=0, tail=0, unc=False, rvpush=False):
		self.__debug('')
		if not isinstance(shot, dict):
			raise TypeError('Shot definition must be dict')
		if audio_string not in ('',None,-1,qshot.NO_VALUE):
			raise DeprecationWarning('audio_string')
		self.set_shot_audio(shot)


##		if Path(shot.get('source','')).ext.lower() in ('.mov','.mp4',',mv4'):
##			return '"%s"' % shot['source']
##		SOLAN_SHOT_HACK = False
##		if shot['_entity']['entity_type']=='Shot' \
##		   and shot['_entity']['projectname']=='solan2'\
##		   and shot['_version']['take_id']:
##			if rvpush:
##				framerange = '-in %i -out %i' % (shot['_version']['source_in'], shot['_version']['source_out'])
##			else:
##				framerange = '%s-%s' % (shot['_version']['source_in'], shot['_version']['source_out'])
##			SOLAN_SHOT_HACK = True
##
##		if not SOLAN_SHOT_HACK:
		if shot.get('cut_in') not in (None, ''):
			if rvpush:
				framerange = '-in %i -out %i' % (shot['cut_in']-head, shot['cut_out']+tail)
			else:
				framerange = '%s-%s' % (shot['cut_in']-head, shot['cut_out']+tail)
		else:
			#No frame range defined, so don't pass any. Rv will default to all files found
			framerange = ''

		imseq = shot.get('source', shot.get('image_sequence'))
		if 'fps' not in shot:
			shot['fps'] = 24

		if '#' in imseq:
			# Whats up with stupid ####
			padding = imseq.count('#')
			imseq = imseq.replace('#'*padding, '%%0%id' % padding)
			if not imseq:
				print shot['code'], 'no path specified; using grey placeholder'
				imseq = 'No path specified for '+shot['code']

		if 'source' not in shot:
			shot['source'] = imseq

		# if using placeholder
		# todo: improve placeholder banana, ONLY when seq
		if imseq.strip().startswith('solid,') or imseq=='solid':
			return self.movieproc(imseq, shot)

		shot['_command_string'] = '[ "%s" %s %s ]' \
		    % (imseq, framerange, shot.get('audio_string',''))

		if self.args['gaps']: # DECREPATING!?
			# http://www.tweaksoftware.com/static/documentation/rv/current/html/rv_manual.html#toc-Subsection-13.1.6
			shot['_command_string'] += ((' [ solid,red=.5,green=.5,blue=.5,'
			                             'audio=sine,freq=500,amp=0.1,'
			                             'start=1,end=%(gaps)s,fps=25.movieproc ] ' % self.args))

		self.__debug("get_"+"shotstring > '%s'" % shot['_command_string'])
		return shot['_command_string']

##		if not imseq:
##			# VERY TEMP HACK
##			# qshot VERSIONS
##			version = shot['version_latest']
##			if not version:
##				imseq = 'solid'
##			else:
##				imseq = shot['version_latest']['path_full']
##				for i in range(2,8):
##					imseq = imseq.replace('%0{0}d'.format(i),'#')
##				framerange = '%s-%s' % (shot['version_latest']['source_in']-head,
##					                    shot['version_latest']['source_out']+tail)

##		elif IMSEQ_UNC:
##			# Quicktime struggles with rendering to network paths with Windows driveletters,
##			#   so auto convert to UNC if output is a QuickTime movie
##			# convert to unc, insert # insrtead of frame number
##			raise Exception('yeah, its getting called')
##			imseq = unc and util.to_unc(imseq) or imseq
##			if '#' not in imseq and '%' not in imseq:
##				imseq = Path(imseq).splitnum('#1', join=True)
##			imseq = '"%s"' % imseq


	def movieproc(self, imseq, shot):
		# todo: Clean this up a bit - if movie has wav, make placeholder same length?
		# otherwise, just make it really short
		# Optionally set placeholder to length of shot. If unknown, just set it to 1 seconds

		length = 6
		try:
			movieproc = dict([x.strip().split('=') \
			                  for x in imseq.replace('solid','').replace(' ','').split(',') if x])
		except:
			movieproc = {}

		shot['_command_string'] = (
		    ' [ solid,red=%(red)s,green=%(green)s,blue=%(blue)s,'
		    'start=%(start)s,end=%(end)s,fps=%(fps)s.movieproc ] ') % {
		        'red':   movieproc.get('red', 0.5),
		        'green': movieproc.get('green', 0.5),
		        'blue':  movieproc.get('blue', 0.5),
		        'start': movieproc.get('start', 1),
		        'end':   movieproc.get('end', 6),
		        'fps':   movieproc.get('fps', 24)}

		return shot['_command_string']


	def add_overlay(self, shot):
		rvio_overlay = shot.get('rvio_overlay')

		if not rvio_overlay:
			return

		rvio_overlay['transparency'] = rvio_overlay.get('transparency', 1.0)
		rvio_overlay['size'] = rvio_overlay.get('size', 17)


		shot['_command_string'] += (' -outres 1280 720 -overlay textburn '
		                            '"%(up_left)s" "%(up)s" "%(up_right)s" '
		                            '"%(down_left)s" "%(down)s" "%(down_right)s" '
		                            '%(transparency)f %(size)f'
		                            ) % rvio_overlay


		slate = (' -leader simpleslate "Qvisten Animation" "Show=Solan" "Shot=%(down)s" '
		         '"Render Date=%(up)s" ') % rvio_overlay
		if rvio_overlay['comp_comments']:
			comment = rvio_overlay['comp_comments']
			#slate += '"Comp Comment=%s" ' % rvio_overlay['comp_comments'][0]
			for i in range(6):
				if len(comment)>i:
					if i == 0:
						slate += '"Comp Comment=%s" ' % comment[i]
					else:
						slate += '".=%s" ' % comment[i]
				else:
					slate += '".=." '

		shot['_command_string'] +=  slate#+' '.join(slate)

	def add_overlay__solan(self, shot, version):
##		rvio_overlay['transparency'] = rvio_overlay.get('transparency', 1.0)
##		rvio_overlay['size'] = rvio_overlay.get('size', 17)
		tasks = dict((t.step, t) for t in shot.tasks)

		artists = ''
		shoot = tasks.get('shoot')
		if shoot and shoot['usernames']:
			usernames = shoot['usernames'].strip().split(',')
			if len(usernames)==1:
				if 'morten' in usernames.lower() or 'janne' in usernames.lower():
					artists = '?, %s' % usernames
				else:
					artists = usernames[0]
			else:
				artists =  usernames[0].strip() + ', ' + usernames[1].strip()
		comp_artist = tasks.get('comp',{}).get('usernames')
		if comp_artist:
			if artists:
				artists += ', '+comp_artist
			else:
				artists = '?, ?, '+comp_artist
		artists = artists.replace('Morten.S','Morten').replace('Marius.j','Marius')

		print version['code'], '  ', artists, '   ',  version['newest'].strftime('%Y-%m-%d')
		rvio_overlay = {
		    'transparency': 0.8,
		    'size': 15,
		    'up_left': version['code'],
		    'up': '',
		    'up_right': version['newest'].strftime('%Y-%m-%d'),
		    'down_left': artists,
		    'down': '',
		    'down_right': '',
		}


		overlay = (' -overlay textburn'
		           ' "%(up_left)s" "%(up)s" "%(up_right)s"'
		           ' "%(down_left)s" "%(down)s" "%(down_right)s"'
		           ' %(transparency)f %(size)f'
		           ' -overlay frameburn .9 1 15'
		           ) % rvio_overlay
		return overlay

	def add_overlay__knutsen(self, shot, version):
##		rvio_overlay['transparency'] = rvio_overlay.get('transparency', 1.0)
##		rvio_overlay['size'] = rvio_overlay.get('size', 17)
		tasks = dict((t.step, t) for t in shot.tasks)

		anim_photo = ''
		shoot = tasks.get('shoot')
		if shoot and shoot['usernames']:
			usernames = shoot['usernames'].split(',')
			if len(usernames)==1:
				anim_photo = usernames[0]
			else:
				anim_photo =  usernames[0].strip() + '/' + usernames[1].strip()


		anim_artist = tasks.get('anim',{}).get('usernames', '')
		if not anim_artist:
			anim_artist = tasks.get('block',{}).get('usernames', '')
			if not anim_artist:
				anim_artist = tasks.get('layout',{}).get('usernames', '')
		if not anim_artist:
			anim_artist = '?'

		render, comp = (tasks.get('light',{}).get('usernames'),
		                tasks.get('comp',{}).get('usernames'))
		if render and comp:
			render_comp = '%s, %s' % (render, comp)
		elif render:
			render_comp = '%s, ?' % render
		elif comp:
			render_comp = '?, %s' % comp
		else:
			render_comp = '?, ?'

		rvio_overlay = {
		    'transparency': 1,
		    'size': 15,
		    'up_left': version['code'],
		    'up': '',
		    'up_right': version['newest'].strftime('%b %d, %Y'),

		    #'down_left': anim_artist,
		    'down_left': '%s, %s' % (anim_artist, render_comp),
		    'down': '',
		    'down_right': ''#render_comp
		}


		overlay = (' -overlay textburn '
		           ' "%(up_left)s" "%(up)s" "%(up_right)s"'
		           ' "%(down_left)s" "%(down)s" "%(down_right)s"'
		           ' %(transparency)f %(size)f'
		           ' -overlay frameburn .9 1 15'
		           ) % rvio_overlay
		return overlay


##		slate = (' -leader simpleslate "Qvisten Animation" "Show=Solan" "Shot=%(down)s" '
##		         '"Render Date=%(up)s" ') % rvio_overlay
##		if rvio_overlay['comp_comments']:
##			comment = rvio_overlay['comp_comments']
##			#slate += '"Comp Comment=%s" ' % rvio_overlay['comp_comments'][0]
##			for i in range(6):
##				if len(comment)>i:
##					if i == 0:
##						slate += '"Comp Comment=%s" ' % comment[i]
##					else:
##						slate += '".=%s" ' % comment[i]
##				else:
##					slate += '".=." '

##		shot['_command_string'] +=  slate#+' '.join(slate)



	def set_shot_audio(self, cut):
		self.__debug('')
		if 'audio' not in cut:
			return
		if cut['audio'] and 'n:/solan2/c:/qvisten/' in cut['audio'].lower():
			# breakpoint 2015-03-16
			cut['audio'] = cut['audio'].lower().replace('n:/solan2/c:/qvisten/', 'c:/qvisten/')

		# solan audio hack
		try:
			take = cut['_entity']
			if take['entity_type']=='Take' and 'anim' not in take['layer']:
				cut['audio'] = ''
			if not cut['audio']:
				cut['audio_string'] = ''
				return
		except:
			pass

##		if not Path(cut['audio']).exists():
##			cut['audio_string'] = ''
##			# sessions DONT use audio_string, so also cear audio entry here
##			cut['audio'] = ''
##			return ''

		if cut.get('audio'):
			if cut['audio'].endswith('-1'):
				cut['audio'] = ''
				cut['audio_string'] = ''
				return ''
			if not Path(cut['audio']).exists():
				cut['audio'] = ''
				cut['audio_string'] = ''
				return ''

			if cut.get('audio_offset_frames'):
				# assertin'
				if cut.get('audio_offset_seconds') is not None:
					calculate_just_to_be_sure = \
					    float(cut['audio_offset_frames']) / (self.rv_options['outfps'] * -1)

					if cut['audio_offset_seconds'] != calculate_just_to_be_sure:
						raise ValueError('audio_offset mismatch')
				else:
					frames = float(cut['audio_offset_frames'])
					fps = self.rv_options['outfps']
					cut['audio_offset_seconds'] = frames / (fps * -1)
			else:
				cut['audio_offset_seconds'] = None

			if cut['audio_offset_seconds']:
				cut['audio_string'] = '"%s" -ao %s' % (cut['audio'], cut['audio_offset_seconds'])
			else:
				cut['audio_string'] = '"%s"' % cut['audio']
		else:
			cut['audio_string'] = ''

		self.__debug("set_shot_audio > '%s'" % cut['audio_string'])

##		if self.rv_options['session_beta']:
##			if cut.get('audio'):
##				return {
##				    'audio': cut['audio'],
##				    'audio_offset': cut['audio_offset_seconds']
##				}
##			else:
##				return {}
##		else:
		return cut['audio_string']


	def get_output(self, output, tempname=True, unc=True, head=0, tail=0):
		if head!=0 or tail!=0:
			print 'Deprecated arguments: head/tail' # breakpoint
		self.__debug('')
		output = Path(output)
		if tempname:
			output = output.parent / 'rvio_in_progress' / output.name
		else:
			output = output.parent / output.name

##		output.parent.mkdir() # craaaazy
		output = unicode(output)
		if os.name=='nt':
			output = output.replace('/', '\\')
		if unc:
			# todo: this is buried pretty deep, isnt't it?
			output = util.to_unc(output)

##		if 'wav' in output and 's:
##			name, ext = os.path.splitext(output)
##			output = Path('%s_h%02d_t%02d%s' % (name, head, tail, ext))

		self.__debug("get_output > '%s'"%output)
		return output


	def has_audio(self):
		return self.args['AUDIO'] not in ('', None)

# 2014-06-13 dont think this is in use
##	def get_outres(self, flag=False):
##		result = ''
##		if not self.args['width']:
##			result = ''
##		else:
##			result = '%s %s' % (self.args['width'], self.args['height'])
##			if flag:
##				result = '-outres ' + result
##		self.__debug("get_outres > '%s'"%result)
##		return result


	def use_session(self):
		if getattr(self, 'RVIO_HACK_2014', None):
			return False
		if self.rv_options['rvpush'] == 'merge':
			return False
		return self.rv_options.get('session_beta')


import qshot.loggers

class Rv(object):
	__logname = 'rv.Rv'
	__debug = qshot.loggers.register_logger(__logname).debug
	rvPushTag2 = None

	def __init__(self,
	             INPUT = None,
	             gaps = 0,
	             network = True,
	             port = 45124,
	             rvpush = False,
	             rvio_overlay = False,
	             rvpush_operation = '',
	             rvpush_tag = RVPUSH_TAG,
	             fullscreen = False,
	             audio = -666,
	             **kwargs):
		self.__debug('')
		if audio!=-666:
			audio
		self.port = port
		self.connection = None
		self.converted = []
		self.errors = []
		self.args = locals().copy()
		del(self.args['kwargs'], self.args['self'])
		self.rv_options = kwargs

		self.rv_options['fullscreen'] = fullscreen
		self.args.pop('fullscreen')

		args = self.args.copy()
		args.update(self.rv_options)
##		self.old_audio = UGLY
##		del(self.args['self'])
		self.playlist = PlayList(**args)

	def play(self, head=0, tail=0, argstring='', rvpush_operation=-1):
		'''Launch shot(s) in Rv'''
		input_string = self.playlist.get_input(head=head, tail=tail, rvpush=True)
		if input_string ==-1: # no_value break
			print 'no_value break 989898'
		if input_string in (-1, qshot.NO_VALUE):
			return
		if 'rv/bin' in sys.executable.replace('\\','/').lower():
			# Play command executed inside Rv
			reload(qshot.scratch)
			qshot.scratch.rv_play(input_string)
		elif self.args['rvpush']:
			return self._rvpush(input_string)
		else:
			self._boring_play(input_string)

		return self._boring_play(input_string, get_command=True)

	def save_session(self):
		sessionfile = self.playlist.get_input()
		return sessionfile

	def _boring_play(self, input_string, get_command=False):
##		rv = qenv.get_rv()
##		fullscreen = ['','-fullscreen'][self.rv_options.get('fullscreen', False) or False]
		cmd = '"{rv}" {fullscreen} {input_string}'
		cmd = cmd.format(rv = qenv.get_rv(),
		                 fullscreen = ('-fullscreen'\
		                               if self.rv_options.get('fullscreen') else ''),
		                 input_string = input_string)
		cmd = cmd.replace('/','\\')


		print '.'*80
		print cmd
		print '.'*80
		if get_command:
			return cmd
		self.command = cmd

		import subprocess
		process = subprocess.Popen(cmd, shell=False,
		                           stdout = subprocess.PIPE,
		                           stderr = subprocess.STDOUT,
		                           creationflags = 0x08000000)
		return self

	def use_session(self):
		if self.args['rvpush_operation'] == 'merge':
			return False
		return self.rv_options['session_beta']

	def _rvpush(self, input_string):
		rvpush_exe = qenv.get_rv().replace('rv.exe', 'rvpush.exe')

		if CONFIG.RV_FULLSCREEN:
			"""
			When calling rvpush with the fullscreen argument, this works the first
			time. The *second* time rvpush is called with the *same* tag and fullscreen, it will crash.

			This works:

			rvpush -tag schrunch set "smptebars,audio=sine,freq=1000,start=1,end=30,fps=30.movieproc"
			rvpush -tag schrunch set "smptebars,audio=sine,freq=5000,start=1,end=30,fps=30.movieproc"

			The second time rvpush is called with a movieproc, it works, but I
			get an error message saying Cannot access file -fullscreen (1).

			rvpush -tag schrunch set "smptebars,audio=sine,freq=1000,start=1,end=30,fps=30.movieproc" -fullscreen
			rvpush -tag schrunch set "smptebars,audio=sine,freq=9000,start=1,end=30,fps=30.movieproc" -fullscreen

			In some cases, when loading sessions, Rv will just crash on the second
			load when the fullscreen argument is included

			Also, I cant put the fullscreen argument anywhere else than at the end
			rvpush -fullscreen -tag schrunch set "smptebars,audio=sine,freq=1000,start=1,end=30,fps=30.movieproc"
			rvpush -tag schrunch -fullscreen  set "smptebars,audio=sine,freq=1000,start=1,end=30,fps=30.movieproc"


			rvpush -tag schrunch set "C:\qvisten_pipeline\rvpushcrash.rv" -fullscreen
			rvpush -tag schrunch set "C:\qvisten_pipeline\rvpushcrash.rv" -fullscreen
			rvpush -tag schrunch set "smptebars,audio=sine,freq=9000,start=1,end=30,fps=30.movieproc" -fullscreen


			rvpush  -fullscreen  -tag schrunch set "smptebars,audio=sine,freq=1000,start=1,end=30,fps=30.movieproc"
			Cannot access file -fullscreen (1)


			Normally, I always cal rvpush with the same tags, since I cant know if the user has closed Rv in the meantime
			I cant know in advance whether the user has clos

			"""
			fullscreen = ('', '-fullscreen')[self.rv_options['fullscreen']]
			if not self.rvPushTag2:
				import time
				self.__class__.rvPushTag2 = str(time.time())
			#else:
			#	fullscreen = ''
			tag = self.rvPushTag2
		else:
			tag = self.args['rvpush_tag']
			fullscreen = ''

		rvpush_operation = self.args['rvpush_operation']
		if rvpush_operation=='new':
			rvpush_operation = 'set'


		"""
		"c:\qvisten_pipeline\programfiles\rv\bin\rvpush.exe" -tag asdasd set -noMovieAudio  "S:\pipeline\qube\temp\rv_jo\2015-09-14\16\7ecb42de-5aec-11e5-ac88-d4bed993c8ff.rv"

		# temp hack for quicktime playing
		# todo: dont wrap the input string in quotes here. Should be done where it is defined
		chunks = [x for x in input_string.split('"')  if x.strip()]
		is_quicktime = any([Path(chunk).ext.lower() in ('.mov','.mp4',',mv4')\
		                    for chunk in chunks])
		"""
		format_strings = {'rvpush_exe':rvpush_exe,
		               'tag': tag,
		               'rvpush_operation': rvpush_operation,
		               'input_string': input_string,
		               'fullscreen': fullscreen}
		noMovieAudio = ['-noMovieAudio', ''][self.rv_options['play_audio']]
		if self.use_session():# and not is_quicktime:
			cmd = ('"{rvpush_exe}" -tag {tag} {rvpush_operation} "{input_string}" {fullscreen} '\
			       .format(**format_strings))
			if os.name=='nt':
				cmd = cmd.replace('/','\\')
		else:
			cmd = ('"{rvpush_exe}" -tag {tag}  {rvpush_operation} {input_string} {fullscreen} '\
			       .format(**format_strings))

		print '.'*80
		print cmd
		print '.'*80
		self.command = cmd

		import subprocess
		process = subprocess.Popen(cmd, shell=False,
		                           stdout=subprocess.PIPE,
		                           stderr=subprocess.STDOUT,
		                           creationflags=0x08000000)
		import time
		tm = time.time()
		i = 0
		while time.time()-tm < 0.5:
			stdout = process.stdout.readline().strip()
			if 'cannot connect to any running RV, starting new one' in stdout:
				return self

		try:
			cmd2 = "%(rvpush_exe)s -tag %(tag)s mu-eval \"play()\"" % locals()
			subprocess.Popen(cmd2, shell=False,
			                 stdout=subprocess.PIPE,
			                 stderr=subprocess.STDOUT,
			                 creationflags=0x08000000)
		except:
			print 'rvpush command failed'

		return self


	def get_command(self, output, head=0, tail=0, tempname=False, **kwargs):
		"""Build an RVIO command."""
		rv_options = self.rv_options.copy()
		rv_options.update(kwargs)
		return self.playlist.rvio_command(output, tempname=tempname,
		                                  head=head, tail=tail, **rv_options)


##	def convert(self, output, callback=None, wait=False, head=0, tail=0,
##	            execute=True, tempname=False, **kwargs):
##		'''Convert the footage to video using RVIO.
##		If ``execute`` is False, only returns the Rvio command.'''
##		self.__debug('')
##
##		if not output:
##			raise ValueError('output not specified')
##
##		cmd = self.playlist.rvio_command(output, tempname=tempname,
##		                                 head=head, tail=tail, **kwargs)
##
##		if not execute:
##			return cmd
##
##		Path(output).parent.mkdir()
##		self.bat = Path().tempfile(suffix='.bat')
##		#self.bat = Path(r'S:\pipeline\qube\temp\rvio_%s_%s.bat').append_date(now=True)
##		self.bat.write(cmd)
##
##		print str(self.bat).replace('/','\\')
##		print ' ]\n'.join(cmd.split(']'))
##
##		if callback:
##			callback(locals())
##
##		if wait:
##			#result = os.system(self.bat)
##			import subprocess, time
##			process = subprocess.Popen(self.bat, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
##			while 1:
##				ANAL = process.stdout.readline()
##				print 'subprocess', ANAL.trim()
##				time.sleep(0.2)
##
##			if result==0:
##				try:
##					temp_output = Path(self.playlist.get_output(output, True, head=head, tail=tail))
##
##					move_to = temp_output.parent.parent / temp_output.name
##					#move_to = move_to.split('__temp')[0] + move_to.ext
##					if move_to.exists():
##						backup = Path(move_to.parent, 'history',
##							          move_to.name).append_date()
##						move_to.rename(backup)
##					temp_output.rename(move_to)
##					return True
##				except Exception as err:
##					print err
##					return False
##			else:
##				return False
##		else:
##			result = os.startfile(self.bat)
##			print cmd
##		return cmd





keys = (
    ('pa'          , 'pixel_aspect_ratio', float, 'Per-source pixel aspect ratio'),
    ('ro'          , 'range_offset'      , int  , 'Per-source range offset'),
    ('fps'         , 'fps'               , float, 'Per-source or global fps'),
    ('ao'          , 'audio_offset_seconds'      , float, 'Per-source audio offset in seconds'),
    ('aof'         , 'audio_offset_frames',int,   'Per-source audio offset in frames'),# not implemented
    ('so'          , 'stereo_offset'     , float, 'Per-source stereo relative eye offset'),
    ('volume'      , 'volume'            , float, 'Per-source or global audio volume (default=1)'),
    ('flut'        , 'file_lut'          , str  , 'Per-source file LUT'),
    ('llut'        , 'source_lut'        , str  , 'Per-source look LUT'),
    ('pclut'       , 'pre_cache'         , str  , 'Per-source pre-cache software LUT'),
    ('cmap'        , 'channel_mapping'   , str  , 'Per-source channel mapping (channel names, separated by ',')'),
    ('crop'        , 'crop'              , int  , 'Per-source crop (xmin, ymin, xmax, ymax)'),
    ('uncrop'      , 'uncrop'            , int  , 'Per-source uncrop (width, height, xoffset, yoffset)'),
    ('in_'         , 'cut_in'            , int  , 'Per-source cut-in frame'),
    ('out'         , 'cut_out'           , int  , 'Per-source cut-out frame'),
    ('noMovieAudio', 'no_audio'          , bool , 'Disable source movie\'s baked-in audio'))




def _hq_take_hack(rv_options, entry):
	import qshot.programs.dragon.paths as tpaths
	takepath = entry['source']
	if '.dgn' in takepath:
		try:
			takedata = tpaths.resolve_takedata_from_path(Path(takepath).parent.parent.parent)
		except:
			takedata = tpaths.resolve_takedata_from_path(Path(takepath).parent.parent) # uh

		paths = tpaths.get_paths(**takedata)
		take_version = rv_options['take_version'] if rv_options else ''
		if take_version == '5k':
			takepath = paths['frame'].replace('.%s', '.jpg')
		elif take_version == 'raw':
			takepath = paths['frame'].replace('.%s', '.cr2')
		else:
			takepath = paths['frame_hq'].replace('.%s', '.jpg')

		entry['source'] = takepath
	return entry



def kill(self):
	'''Kill all running instances of RV Solo.'''
	os.system("taskkill /im rv.exe /f")

def compare(first, second):
	print ':LHHG'

"""
if __name__=='__main__':
	# solan: cut_in is 47, but footage starts on 1
	rv = Rv(
		[{'audio': FEATURE+u'solan/editorial/sequences/q002.0/audio/q002.0_s002.0_h06_t06.wav',
	      'audio_offset_frames': 0,
	      'code': u'q002.0_s002.0',
	      'cut_in': 47,
	      'cut_out': 96,
	      'source': (r'N:\solan\footage\q002.0\shots\q002.0_s002.0\output_comp\v001'
	                 r'\q002.0_s002.0_comp_v001.%04d.jpeg')
	      }])
	rv.play()



{'audio': u'N:/knutsen/editorial/sequences/q002.0/audio/q002.0_v001.wav',
				   'audio_offset_frames': 0,
				   'cut_in': 1001,
				   'cut_out': 1369,
				   'edit_in': 0,
				   'edit_out': 368,
				   'image_sequence': Path(u'N:\\knutsen\\footage\\q002.0\\shots\\q002.0_s001.0\\output_layout\\v001\\q002.0_s001.0_layout_v001.%05d.jpg'),
				   'output_dir': Path(u'N:/knutsen/editorial/sequences/q002.0'),
				   'output_name': u'q002.0_layout.mov'},
"""
