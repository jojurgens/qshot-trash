import time
import qshot
from qshot.api.all import find, check_unique_code, merge_one_to_one, merge_one_to_many
import qshot.api.find as api_find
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
##            'quicktime': {'auto_load': False,
##                           'auto_play': True,
##                           'loop': False,
##                           'play_audio': True,
##                           'play_with_quicktime': True,
##                           'play_with_rv': True},
##            'quicktime_in_rv': True,
            'rvpush': 'set',
            'session_beta': True}

vc = m.Shot.get_column_info_all()

def print_timing(t):
	for k,v in t.items():
		print '    ' + k.ljust(33),v

def sync_movies_versions(projectname, step=qshot.NO_VALUE):
	tm = time.time()
	versions = find('Version', projectname='knutsen', step=step).execute2()
	print 'Found %i versions in %i sec' % (len(versions.raw), round(time.time()-tm, 3))
	tm = time.time()
	movies   = find('Movie',   projectname='knutsen', step=step)
	print 'Found %i movies in %i sec' % (len(versions.raw), round(time.time()-tm, 3))

	moviedict = dict((x['code'], x) for x in movies.iter())
	versiondict = dict((x['code'], x) for x in versions.iter())
	versions_matched = {}
	versions_orphans = {}
	movie_matched = {}
	movie_orphans = {}

	for mov in movies.iter():
		code = mov['code']
		if code in versiondict:
			movie_matched[code] = mov, versiondict[code]
		else:
			movie_orphans[code] = mov

	for ver in versions.iter():
		code = ver['code']
		if code in moviedict:
			versions_matched[code] = ver, moviedict[code]
		else:
			versions_orphans[code] = ver

	updates_movie = []
	updates_version = []
	for code, (mov, ver) in movie_matched.items():
		if mov['version_id'] != ver['id']:
			if mov['version_id']:
				mov['version_id']
			updates_movie.append({'id': mov['id'],
				                  'version_id': ver['id']})
		if ver['movie_path'] != mov['path_base']:
			if ver['movie_path']:
				ver['movie_path']
			updates_version.append({'id': ver['id'],
		                            'movie_path': mov['path_base']})

	def activity(changes=None, result=None, **kwargs):
		changes
	api_db.batch_update('Movie', updates_movie,
	                    declarative=DECLARATIVE, callback=activity)
	api_db.batch_update('Version', updates_version,
	                    declarative=DECLARATIVE, callback=activity)
	#api_db.batch_update('Version', updates_version, declarative=False)

##if __name__=='__main__':
##	versions = find('Version', projectname='knutsen').execute2()
##	tm = time.time()
##	versions = find('Version', projectname='knutsen').execute2()
##	print 'Found %i versions in %s sec' % (len(versions.raw), round(time.time()-tm, 3))
##	tm = time.time()
##	movies   = find('Movie', projectname='knutsen')
##	print 'Found %i movies in %s sec' % (len(versions.raw), round(time.time()-tm, 3))
##
##
##	sync_movies_versions('knutsen')
##	merge_one_to_one('MOVIE', 'VERSION', 'version_id', versions.raw, movies.raw)
##	movies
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


def export_quicktime(entity_type, entities,
                     create_new=True, update_existing=True, update_same=False,
                     playback_settings=_OPTIONS, error_callback=None):
	import datetime as dt
	import qshot.apps.export_movie.output_paths as outpaths

	import qshot.programs.rv.session as rvsession
	import qshot.programs.rv.rv as rv
##	shits = []
##	dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
##	now = dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')
	NEW, SAME, UPDATE, ACTIVITY = [],[],[],[]

	import qshot.projectpaths.projectpaths as prp
	prpaths = prp.ProjectPaths('knutsen')
	for i, entity in enumerate(entities):
		#if not e['version_latest']:
		#	continue
		version = entity['version_latest']
		#do_rv(entity_type, entities, step, playback_settings, error_callback): # step arg is 2.4
		#session = do_rv(entity_type, e, playback_settings, error_callback)

##		options, playlist = rvplayback.do_playlist(entity_type, [entity],
##		                                           playback_settings, error_callback)
		options, playlist = rv.get_playlist_from_shotlist(None, [entity],
		                                                  PAGE_TYPE='Shot',
		                                                  OPTIONS=playback_settings)
		session = rv.Rv(playlist,
			             #rvpush = True,
			             rvpush_operation = 'set',
			             rvpush_tag = str(int(time.time())),
			             outfps = 24,
			             **options)
		#session.play()

		#session.playlist.rv_options.update({'max_width': 1280,
		#	                                'max_height': 720})
		session.playlist.RVIO_HACK_2014 = True
		#continue

		import qshot.projectpaths.projectpaths as prp
		outpath = prpaths.get('movie_shot', seqname=entity['seqname'],
			                  shotname=entity['code'], step=version['step'])
		outpath = outpath.parent / version['code'] + '.mov'
		cmd = session.get_command(outpath, max_width=1280, max_height=720)

		if not outpath.exists():
			NEW.append(cmd)
		else:
			movie_date = outpath.modified().datetime
			if outpath.modified().datetime < version['newest']:
##				text = ('UPDATE {version_code}\n'
##				        '   version date: {version_date}\n'
##				        '   movie date:   {movie_date}')\
##				   .format(version_code = version['code'],
##				           version_date = version['newest'].strftime('%Y-%m-%d %H.%M.%S'),
##				           movie_date = movie_date.strftime('%Y-%m-%d %H.%M.%S'))

				UPDATE.append({
				    'version_code': version['code'],
				    'version_id': version['id'],
				    'shot_code': entity['code'],
				    'shot_id': entity['id'],
				    'movie': outpath,
				    'movie_date': movie_date,
				    'qube_id': None,
				    'command': cmd
				})
				#ACTIVITY.append(text)
				#print '\n'+text

			else:
				SAME.append(cmd)
		#print '%i of %i: %s' % (i+1, len(entities), cmd)

	if UPDATE:
		for entry in UPDATE:
			job = submit_rvio_to_qube(entry['command'])
			entry['qube_id'] = job['id']

	UPDATE
##		import qshot.programs.rv.session as sessionfile
##		sessionfilepath = sessionfile._session_path()
##		sessionfilepath = Path(sessionfilepath).up(2) / 'quicktime_export'
##		sessionfilepath = sessionfilepath.append_date()
##		for i, cmd in enumerate(commands):
##			Path(sessionfilepath, 'movie_%05d.bat' % i).write(cmd)
##			sessionfilepath











##import os, sys, imp
##
##x = os.path.dirname(__file__)
##while os.path.basename(x) != 'qshot':
##	x = os.path.dirname(x)
##startup = imp.load_module('startup', *imp.find_module('startup', [x]))
##startup.startup()
##del(imp, startup)
##
##import qshot.reader2 as r2
##import qshot.api.find as api_find
##from qrender import config as rconfig
##import qshot.programs.rv.rv as qrv
##from qshot import Path
##
##_OPTIONS = {u'audio_offset': 0,
##            u'format': u'proxy',
##            u'fullscreen': False,
##            u'play_audio': True,
##            'playback_range': {},
##            'max_width': 1280,
##            'max_height': 720,
##            u'quicktime': {u'auto_load': False,
##                           u'auto_play': True,
##                           u'loop': False,
##                           u'play_audio': True,
##                           u'play_with_quicktime': True,
##                           u'play_with_rv': True},
##            u'quicktime_in_rv': True,
##            u'rvpush': u'set',
##            u'session_beta': True}
##
##def export_sequence_quicktimes(projectname, logfile):
##	reload(r2)
##	LOG = []
##	seqs = api_find.fancyfind('Sequence', projectname='knutsen')
##	jobs, playlists = [],[]
##	for seq in seqs.raw:
####		if seq['code'] in ('q001.0','q002.0','q002.5','q003.0','q004.0'):
####			continue
##		for step in ('layout','anim','render','comp','sim','date'):
##			seqname = seq['code']
##
##			if projectname=='knutsen':
##				output = Path(('N:/knutsen/editorial/sequences/{seqname}/'
##					          '{seqname}_{step}.mov').format(**locals()))
##			else:
##				raise Exception('projectname')
##
##			#try:
##			options, playlist = \
##			    qrv.get_playlist_from_shotlist(None, [seq],
##			                                   PAGE_TYPE='Sequence',
##			                                   STEP_when_called_from_another_script=step,
##			                                   OPTIONS=_OPTIONS)
####			except Exception as :
####				LOG.append('Skip %s %s' % (seqname, step))
####				print 'SKIP', seqname, step
####				continue
##			playlists.append(playlist)
##			version_dates = sorted([x['_version']['newest'] for x in playlist if x['_version']])
##			if not version_dates:
##				LOG.append('No versions: %s %s' % (seqname, step))
##				print 'No versions on %s %s' % (seqname, step)
##				continue
##			if output.exists():
##				if version_dates[-1] < output.modified().datetime:
##					print 'Up to date: ',output
##					LOG.append('Up to date: %s %s' % (seqname, step))
##					continue
####				print output
####				print version_dates[-1].strftime('%Y-%m-%d %H.%M.%S')
####				print output.modified().datetime.strftime('%Y-%m-%d %H.%M.%S')
####			continue
##
##			print 'CONVERT', output
##			LOG.append('CONVERT: %s %s' % (seqname, step))
##			rv = qrv.Rv(playlist,  outfps=24, **options)
##			#session = rv.playlist.save_session()
##			cmd = rv.playlist.rvio_command(output, tempname=False)
##
##			job = submit_rvio_to_qube(cmd, seqname, projectname, step)
##			jobs.append(job)
##
##			LOG.append('Submitted: %i: %s' % (job['id'], cmd))
##			print('Submitted: %i: %s' % (job['id'], cmd))
##
##	logfile.write('\n'.join(LOG))
##	return jobs
##



def submit_rvio_to_qube(cmd):
	from qrender import config as rconfig
	apps_qube = _import_qube()

	output = cmd.split('"')[-2]
	name = Path(output).stem
	Path(output).parent.mkdir()

	projectname = 'knutsen'
	ARGS = {
	    'name': '%s-%s-(rvio)' % (projectname, name),
	    'cpus': 1,
	    'groups': 'rvio', # yeah yeah watev
	    'prototype': 'cmdline',
	    'priority': 40,
	    'reservations': 'host.processors=1+,global.rvio=1',
	    #'agenda':   None, # qb.genchunks(1, '1'), # don't split job
	    'package': {'-o':         cmd.split('"')[-2],

##	                '-codec':     cmd.codec,
##	                '-quality':   cmd.quality,
##	                '-outfps':    cmd.outfps,
##	                #'-overlay':   self._get_overlay(frameburn),# temp hack
##
##	                '-rthreads':  cmd.rthreads,
##	                '-outgamma':  cmd.outgamma,
##	                '-outres':    cmd.outres,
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

def do_it(projectname):
	logfile = Path(Path(__file__).parent,
		           'export_sequence_quicktimes/log.txt').append_date(now=True)
	logfile.write('hello')

	errorlogfile = Path(Path(__file__).parent,
		                'export_sequence_quicktimes/errors.txt').append_date(now=True)

	FILE = open(errorlogfile, 'a')
	sys.stderr = FILE
	export_sequence_quicktimes(projectname, logfile)

	if errorlogfile.size()==0:
		sys.stderr = None
		FILE.close()
		errorlogfile.remove()




if __name__=='__main__':
	#sync_movies_versions('knutsen')
	from qshot.api.entitylist import VersionList
	tm = time.time()
	comp_versions = find('Version',
	                     projectname='knutsen',
	                     step = 'comp',
	                     result_class = VersionList,
	                     #movie_path='',
	                     )
	comp_versions.execute()
	print '%i versions: %s sec' % (len(comp_versions), round(time.time()-tm, 3))

	tm = time.time()
	shots = comp_versions.fetch_shots()
	print '%i shots: %s sec' % (len(shots), round(time.time()-tm, 3))

	tm = time.time()
	movies = comp_versions.fetch_movies()
	print '%i movies w shots: %s sec' % (len(comp_versions), round(time.time()-tm, 3))
	movies
##	versions_without_movies
##	for v in versions_without_movies:
##		print v['code'], v['newest'], v['PATH']

##	shots = []
##	from copy import deepcopy
##	for v in versions_without_movies:
##		shot = v['shot'].copy()
##		shot['version_latest'] = shot['versions'][0]
##		del(shot['versions'])
##		shots.append(shot)
##
##	export_quicktime('Shot',  shots, create_new=False, update_existing=True)