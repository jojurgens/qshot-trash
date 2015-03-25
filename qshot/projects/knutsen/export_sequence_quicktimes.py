import time
import qshot
import qshot.api.entitylist as _entitylist
#from qshot.api.find import find
from qshot.api._base import check_unique_code, merge_one_to_many, _merge_one_to_one_MOTHERFUCKER1
import qshot.api.find as api_find
import qshot.api.find as api_base
import qshot.api.db as api_db
import qshot.sql.model as m
import qshot.sql.helpers as sqh
from qshot import Path
DECLARATIVE = True

_OPTIONS = {'audio_offset': 0,
            'format': 'proxy',
##            'fullscreen': False,
            'play_audio': True,
            'playback_range': {},
            'max_width': 1280,
            'max_height': 720,
            'rvpush': 'set',
            'session_beta': True}

vc = m.Shot.get_column_info_all()

"""
C:/qvisten/solan2/editorial/sequences/q003.0/shots/comp/q003.0_s001.0_comp_night.mov
"""

def print_timing(t):
	for k,v in t.items():
		print '    ' + k.ljust(33),v

def sync_movies_versions(projectname, step=qshot.NO_VALUE):
	movie_step = step
##	SOLAN_HACK = step in ('denoise','cleanup')
##	if SOLAN_HACK: # special solan2 hackety
##		movie_step = 'comp'
	tm = time.time()

	tm = time.time()
	versions = api_find.find('Version', projectname=projectname, step=step).execute2()
	print 'Found %i versions in %i sec' % (len(versions), round(time.time()-tm, 3))
	tm = time.time()
	movies   = api_find.find('Movie',   projectname=projectname, step=movie_step)
	print 'Found %i movies in %i sec' % (len(versions), round(time.time()-tm, 3))

	moviedict = dict((x['code'], x) for x in movies)
	versiondict = dict((x['code'], x) for x in versions)
	versions_matched = {}
	versions_orphans = {}
	movie_matched = {}
	movie_orphans = {}


# special solan2 hackety
##	if SOLAN_HACK:
##		for v in versions:
##			if v.code.startswith('q2') or v.code.startswith('q6'):
##				continue
##			code = v['code'][:13] + '_comp'
##			if code in moviedict:
##				movie_matched[code] = moviedict[code], v
##			else:
##				movie_orphans[code] = v
##	else:
	if 1:
		for mov in movies:
			code = mov['code']
			if projectname=='solan2':
				if step == 'animatic':
					continue
				elif step == 'shoot':
					# silly dragon take names discrepancy
					code = code[:13].replace('-','.') + code[13:].replace('-','_')+'_shoot'
				elif step == 'denoise':
					code = mov['shotname'] + '_comp_v001'
				elif step == 'comp':
					if mov['shotname'] in [u'q009.0_s013.5', u'q020.0_s002.0',
						                   u'q043.0_s002.0','q003.0_s001.0']:
						# v002 v003 shots
						continue
					else:
						code += '_v001'

			if code in versiondict:
				movie_matched[code] = mov, versiondict[code]
			else:
				movie_orphans[code] = mov

	# match versions to movies; in order to set movie_path on version
	for ver in versions:
		code = ver['code']
		if versions[0]['projectname']=='solan2':
			code = code[:13] + '_comp'
		if code in moviedict:
			versions_matched[code] = ver, moviedict[code]
		else:
			versions_orphans[code] = ver

	updates_movie = []
	updates_version = []
	for code, (mov, ver) in movie_matched.items():
		if mov['version_id'] != ver['id']:
			#if mov['version_id']:
			#if ver['step']=='comp' and step in ('denoise','cleanup'):
##			if step in ('denoise','cleanup'):
##				# On Solan, while no comp exists, we just use the denoise or cleanup
##				# version as source for the comp movie. So do not set the version on
##				# movies to either denoise or cleanup, since we dont know if it's based
##				# on the denoise, cleanup or comp version
##				pass
##			else:
			updates_movie.append({'id': mov['id'],
			                      'version_id': ver['id']})
		if ver['movie_path'] != mov['path_base']:
			print ver, mov
			updates_version.append({'id': ver['id'],
		                            'movie_path': mov['path_base']})

	def activity(changes=None, result=None, **kwargs):
		changes

	api_db.batch_update('Movie', updates_movie,
	                    declarative=DECLARATIVE, callback=activity, events=False)
	api_db.batch_update('Version', updates_version,
	                    declarative=DECLARATIVE, callback=activity, events=False)



import qshot.api.db as db
from UserList import UserList
class VersionList(UserList):
	"""Just trying out"""
	def __init__(self, data):
		super(VersionList, self).__init__(data)
		import datetime as dt
		self._object_created = dt.datetime.now()
		self.__DATA = self.data

		import qshot.entities.version.model as vmodel
		for v in data:
			# temp
			v['PATH'] = vmodel.pathXX(v)

	def fetch_shots(self, connection=None):
		if not self.data:
			return self
		link_type = 'Shot'
		relation_column = link_type.lower()+'_id' # shot_id
		this_side_versions = dict((x[relation_column],x) for x in self.data)
		ids = map(str, [x[relation_column] for x in self.data if x[relation_column]])
		orphans = [x for x in self.data if not x[relation_column]]
		if orphans:
			print 'WARNING: Orphan Version:', orphans[0]['id']

		connection = connection or db.ConnectionWrapper()

		other_side = connection.execute('SELECT * FROM Shot WHERE id IN (%s)'\
		                                % ','.join(map(str,ids)),
		                                entity_type = 'Shot')
		#other_side_shots = dict((x['id'],x) for x in other_side_shots)

		#merge_one_to_one('MOVIE', 'SHOT', 'shot_id', shots.raw, movies.raw)
		merge_one_to_many(other_side, 'versions',
		                  self.data, 'shot', 'shot_id')
		#by_code = dict((v['code'],v) for v in self.data)
		for v in self.data:
			v['shot']['project'] = v['project']
		return self



def submit_rvio_to_qube(projectname, cmd):
	from qrender import config as rconfig
	apps_qube = _import_qube()

	output = cmd.split('"')[-2]
	name = Path(output).stem
	Path(output).parent.mkdir()
	ARGS = {
	    'name': '%s-%s-(rvio)' % (projectname, name),
	    'cpus': 1, # ?
	    'groups': 'rvio', # yeah yeah watev
	    'prototype': 'cmdline',
	    'priority': 40,
	    'reservations': 'host.processors=1+,global.rvio=1',
	    #'agenda':   None, # qb.genchunks(1, '1'), # don't split job
	    'package': {'-o':         cmd.split('"')[-2],
	                '-codec':     cmd.codec,
	                '-quality':   cmd.quality,
	                '-outfps':    cmd.outfps,
	                #'-overlay':   self._get_overlay(frameburn),# temp hack
	                '-rthreads':  cmd.rthreads,
	                '-outgamma':  cmd.outgamma,
	                '-outres':    cmd.outres,
	                '-v': 1,  # verbose
	                #'-vv': 1, # very verbose
	                'cmdline': str(cmd),
##	                'executable':        cmd.executable,
##	                'input':             'xxx',
	                'rangeExecution':    'individual',
	                'simpleCmdType':     'RV (rvio)',
	                'regex_errors':      rconfig.get_regex_errors('rvio'),
	                'regex_highlights':  rconfig.regex_highlights['rvio'],
	                'regex_outputPaths': rconfig.regex_outputPaths['rvio']
	                }}
	for k, v in ARGS.items():
		if isinstance(v, unicode):
			ARGS[k] = str(v)
	for k, v in ARGS['package'].items():
		if isinstance(v, unicode):
			ARGS['package'][k] = str(v)

	job = apps_qube.submit(ARGS, print_=False)[0]

	return job


def _import_qube():
	import os, sys, imp
	print 'PIKK OG PUNG'
	print os.getenv('USERNAME')
	print 'c', os.path.exists('c:/')
	print 's', os.path.exists('s:/')
	print 'n', os.path.exists('n:/')
	print 'p', os.path.exists('p:/')

	if not os.path.exists('s:/'):
		raise Exception('s is missing')

	sys.path.insert(0, r'S:\pipeline\qscripts\qscripts_current\qscripts')
	try:
		import apps.qube as apps_qube
	except Exception as err:
		print 'SATANS ERROR'
		print repr(err)
		print sys.executable
		print 'c', os.path.exists('c:/')
		print 's', os.path.exists('s:/')
		print '\nsyspath after:'
		print '\n'.join(sys.path)
		sys.path.pop(0)
		apps_qube = None
		raise err

	return apps_qube


def export_quicktime(entity_type, entities,
                     create_new=True, update_existing=True, update_same=False,
                     playback_settings=_OPTIONS, error_callback=None, batch=False):
	import datetime as dt
	import qshot.apps.export_movie.output_paths as outpaths

	import qshot.programs.rv.session as rvsession
	import qshot.programs.rv.rv as rv
##	shits = []
##	dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
##	now = dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')
	NEW, SAME, UPDATE, ACTIVITY = [],[],[],[]

	# init ProjectPaths - gives us the path to write each shot quicktime to
	import qshot.projectpaths.projectpaths as prp
	prpaths = prp.ProjectPaths(entities[0]['projectname'])

	for i, entity in enumerate(entities):
		"""
		The version is set on each shot as 'version_latest'. This will be the
		newest version of given step (or any step, if step is set to Date). This
		uses the same code as what is used to decide which version is displayed in
		QshotGui's shotlist"""
		version = entity['version_latest']

		if entity['projectname'] == 'solan2' and 'q20' in entity['code']:
			continue
		if 'q666' in entity['code']:
			continue
		if 'for_teaser_only' in version['code']:
			continue

		options, playlist = rv.get_playlist_from_shotlist(None, [entity],
		                                                  PAGE_TYPE='Shot',
		                                                  OPTIONS=playback_settings)
		session = rv.Rv(playlist,
			             #rvpush = True,
			             rvpush_operation = 'set',
			             rvpush_tag = str(int(time.time())),
			             outfps = 24,
		                 force_size_hack = (1280,0),
			             **options)
		#session.play()

		session.playlist.RVIO_HACK_2014 = True

		import qshot.projectpaths.projectpaths as prp
		outpath = prpaths.get('movie_shot', seqname=entity['seqname'],
			                  shotname=entity['code'], step=version['step'])
		outpath = outpath.parent / version['code'] + '.mov'
		cmd = session.get_command(outpath, max_width=1280, max_height=720)

		entry = {'version_code': version['code'],
		         'version_id': version['id'],
		         'shot_code': entity['code'],
		         'shot_id': entity['id'],
		         'movie': outpath,
		         'movie_date': None,
		         'qube_id': None,
		         'command': cmd,
		         'edit_info': version.edit_info()}
		if not outpath.exists():
			NEW.append(entry)
		else:
			movie_date = outpath.modified().datetime
			entry['movie_date'] = movie_date
			if outpath.modified().datetime < version['newest']:
				UPDATE.append(entry)
			else:
				SAME.append(cmd)
		print '%i of %i: %s' % (i+1, len(entities), cmd)

	projectname = entities[0].projectname
	project_id = entities[0].project_id
	def do_submit(what, entries):
		TEXT = []
		PATHS = []
		now = dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')
		for entry in entries:
			if not batch:
				job = submit_rvio_to_qube(projectname, entry['command'])
				entry.update({
					'qube_id': job['id'],
					'qube_submit_date': dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')})

			text = ('{edit_info}'
			        '\n\tversion/shot id:    {version_id}/{shot_id}'
			        '\n\tmovie:              {movie}'
			        '\n\tcommand:            {command}'
			        '\n\tqube:               id: {qube_id} - date: {qube_submit_date}').format(**entry)
			TEXT.append(text)
		text = '\n'.join([e['movie'] for e in entries])
		text += '\n\n' + '\n\n'.join(TEXT)
		print text

		activity = m.Activity(code = 'quicktime_%s-%s-%s' % (what, projectname,now),
		                      name = ('%s %i Quicktimes (%s)' \
		                              % (what.capitalize(),len(entries), projectname)),
	                          project_id = entities[0].project_id,
	                          projectname = projectname,
	                          text = text,
		                      data = entries)
		activity.add_to_session()

	for x in UPDATE:
		print '-update:',x['movie']
	for x in NEW:
		print '-new:   ',x['movie']

	if UPDATE:
		do_submit('update', UPDATE)
	if NEW:
		do_submit('create', NEW)

	m.Activity.commit()
	for x in UPDATE:
		print 'UPDATE',x['movie']
	for x in NEW:
		print 'NEW   ',x['movie']
	return {'new': NEW, 'update': UPDATE, 'same': SAME}

def update_movies(projectname, step):
	from qshot.api.entitylist import VersionList
	tm = time.time()
	versions = api_find.find('Version',
	                         projectname=PROJECT,
	                         #step = ['layout','anim','block','render'],
	                         step = step,
	                         master = True,
	                         movie_path='')
	versions

	print '%i versions: %s sec' % (len(versions), round(time.time()-tm, 3))

	tm = time.time()
	version_shots = versions.fetch_shots()
	print '%i shots: %s sec' % (len(version_shots), round(time.time()-tm, 3))

	tm = time.time()
	version_movies = versions.fetch_movies()
	print '%i movies w shots: %s sec' % (len(version_movies), round(time.time()-tm, 3))

	# In order to use the rv functionality, we need to set the latest_version
	# field on each shot, since that's the way it works with QshotWindow. Note
	# that here may be multiple entries for some shots - each with their own
	# version_latest, since there may be several versions for the same shot to
	# convert

	shots = []
	for version in versions:
		shot = version['shot'].copy()
		version = version.copy()
		shot['version_latest'] = version
		shots.append(shot)

	shots = _entitylist.ShotList()._inject_data(shots)
	tasks = shots.fetch_tasks()

	export_quicktime('Shot', shots,
	                 create_new=True,
	                 update_existing=False,
	                 batch=False)

if __name__=='__main__':
	PROJECT = 'solan2'
	STEP = 'comp' # single step, or ['layout','anim','block','render']
	sync_movies_versions(PROJECT, STEP)
