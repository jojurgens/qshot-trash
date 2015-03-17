import time
import qshot
from qshot.api.all import find, check_unique_code, merge_one_to_one, merge_one_to_many
import qshot.api.find as api_find
import qshot.api.db as api_db
import qshot.sql.model as m
import qshot.sql.helpers as sqh
DECLARATIVE = True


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
			updates_movie.append({'id': mov['id'],
				                  'version_id': ver['id']})
		updates_version.append({'id': ver['id'],
	                            'movie_path': mov['path_base']})

	def activity(changes=None, result=None, **kwargs):
		changes
	api_db.batch_update('Movie', updates_movie,
	                    declarative=DECLARATIVE, callback=activity)
	api_db.batch_update('Version', updates_version,
	                    declarative=DECLARATIVE, callback=activity)
	#api_db.batch_update('Version', updates_version, declarative=False)

if __name__=='__main__':
	sync_movies_versions('knutsen')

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


	def fetch_replies(self, connection=None):
		notedict = dict((x['id'],x) for x in self.data)
		connection = connection or db.ConnectionWrapper()
		replies = connection.execute('SELECT * FROM Reply where note_id IN (%s)'\
			                         % ','.join(map(str,notedict.keys())))
		for rep in replies:
			note = notedict[rep['note_id']]
			rep['note'] = note
			note.setdefault('replies',[])
			note['replies'].append(rep)
		return self

	def fetch_shots(self, connection=None):
		link_type = 'Shot'
		relation_column = link_type.lower()+'_id' # shot_id
		this_side_versions = dict((x[relation_column],x) for x in self.data)
		ids = map(str, [x[relation_column] for x in self.data])
		connection = connection or db.ConnectionWrapper()

		other_side = connection.execute('SELECT * FROM Shot WHERE id IN (%s)'\
		                                % ','.join(map(str,ids)),
		                             entity_type='Shot')
		#other_side_shots = dict((x['id'],x) for x in other_side_shots)

		#merge_one_to_one('MOVIE', 'SHOT', 'shot_id', shots.raw, movies.raw)
		merge_one_to_many(other_side, 'versions',
		                   self.data, 'shot', 'shot_id')
		return self


##versions_without_movies = find('Version',
##                               projectname='knutsen',
##                               shot_id = 17516,
##                               movie_path='').execute2()
##versions_without_movies = VersionList(versions_without_movies.raw)
##versions_without_movies.fetch_shots()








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
	output = cmd.split('"')[-2]
	name = Path(output).stem
	Path(output).parent.mkdir()
	return
	projectname = 'knutsen'
	ARGS = {
	    'name': '%s %s (rvio)' % (projectname, name),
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

	apps_qube = _import_qube()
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
	COMMANDS = [c.strip() for c in COMMANDS.split('\n') if c]
	for c in COMMANDS:
		submit_rvio_to_qube(c)


##if __name__=='__main__':
##	do_it('knutsen')
##	sys.exit(0)
##"""