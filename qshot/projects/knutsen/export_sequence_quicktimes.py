import time
from qshot.api.all import find
import qshot.api.find as api_find
import qshot.api.db as api_db
from qshot.sql.model import Movie,Version

##movie = Movie.find_one(Movie.code=='q002.0_s001.0_comp_v001',
##                        Movie.projectname=='knutsen')#, joinedload=['shots'])
##version = Version.find_one(Version.code=='q002.0_s001.0_comp_v001',
##                           Version.projectname=='knutsen')#, joinedload=['shots'])

def print_timing(t):
	for k,v in t.items():
		print '    ' + k.ljust(33),v

if __name__=='__main__':
	connection = api_db.connect()
	movies = find('Movie',
		          projectname = 'knutsen',
		          step = 'comp')
	movies.execute2(connection)

	tm = time.time()
	versions = find('Version',
		            projectname = 'knutsen')
	print 'first shit', round(time.time()-tm, 3)
	versions.execute2(connection)

	print'-'*80
	tm = round(time.time()-tm, 3)
	versions.print_query()
	print '* VERSIONS',tm,len(versions.raw)
	print_timing(versions._timing)
	print'-'*80

	# --------------------------------------------------------------------------

	tm = time.time()
	movies = find('Movie',
		          projectname = 'knutsen',
		          step = 'comp')
	movies.execute2(connection)

	print'-'*80
	tm = round(time.time()-tm, 3)
	movies.print_query()
	print '* MOVIES',tm,len(movies.raw)
	print'-'*80

	# --------------------------------------------------------------------------

	tm = time.time()
	shots = find('Shot',
		         projectname = 'knutsen')
	shots.execute2(connection)

	print'-'*80
	tm = round(time.time()-tm, 3)
	shots.print_query()
	print '* SHOTS',tm,len(shots.raw)
	print'-'*80

	# redundant
	master_versions1 = shots.fetch_master_versions('comp').values()
	master_versions2 = [s['version_latest'] for s in shots.raw]


	tm = time.time()
	versions = find('Version',
		            projectname = 'knutsen')
	print 'first shit', round(time.time()-tm, 3)
	versions.execute2(connection)

	print'-'*80
	tm = round(time.time()-tm, 3)
	versions.print_query()
	print '* VERSIONS',tm,len(versions.raw)
	print_timing(versions._timing)
	print'-'*80


def merge_one_to_many(one_key, many_key, match_on, one_list, many_list):
	#target_dict = dict((x['id'],x) for x in target)
	if not isinstance(one_list, list) or not isinstance(many_list, list):
		raise TypeError('Expected list')
	many_dict = {}
	for x in many_list:
		many_dict.setdefault(x[match_on], [])
		many_dict[x[match_on]].append(x)

	for x in one_list:
		other_side = many_dict.get(x['id'], [])
		x[one_key] = many_dict.get(x['id'], [])
		for y in other_side:
			y[many_key] = x



def merge_one_to_one(one_key, many_key, match_on, one_list, many_list):
	merge_one_to_many(one_key, many_key, match_on, one_list, many_list)
	for x in one_list:
		x[one_key] = x[one_key][0] if x[one_key] else None

if __name__=='__main__':
	merge_one_to_many('MOVIES', 'SHOT', 'shot_id', shots.raw, movies.raw)
	merge_one_to_one('MASTER_VERSION', 'SHOT', 'shot_id', shots.raw, master_versions1)


def check_unique_code(entities):
	names =	dict((x['code'], []) for x in entities)
	for x in entities:
		names[x['code']].append(x)
	dupes = []
	for key, values in names.items():
		if len(values)>1:
			dupes.append((key,values))
	return dupes

if __name__=='__main__':
	dupe_names = check_unique_code(versions.raw)
	versions


##def update(entity_type, changes,
##           commit=None,
##           declarative=True,
##           execute_raw_sql = False,
##           events=None,
##           return_records=False):
##	if declarative and execute_raw_sql:
##		raise ValueError('declarative and execute_raw_sql cannot both be True')
##	if not declarative and not execute_raw_sql:
##		raise ValueError('declarative and execute_raw_sql cannot both be False')
##	# etc
##
##	if not declarative:
##		if commit or events:
##			raise ValueError('commit and events cannot be used when declarative is False')
##		if events:
##			raise ValueError('commit')
##
##	result = {'columns': [], 'changed': {}, 'unchanged': [], 'records': None}
##	if not changes:
##		return result
##
##	table = m.TABLES[entity_type]
##	columns = table.columns().keys()
##
##	if declarative:
##		entities_by_id = _update_declarative(changes, entity_type, columns, result, commit, events)
##	elif execute_raw_sql:
##		_update_raw(changes, columns, table, commit)
##
####	else:
####		for change in changes:
####			for k, value in change.items():
####				if k == 'id' or k.startswith('__'):# not in columns:
####					continue
####				if k in columns:
####					update = table.__table__.update()\
####				        .where(table.id==change['id'])\
####				        .values({'_thumbnail': 'asdasd'})#k: value,
####						#.values(_thumbnail='asssdd23d')#k: value,
####						#.values({'_thumbnail': 'asdasd'})#k: value,
####					print update
####				else:
####					print 'Not a column:', k
##
##
##	if return_records:
##		if declarative:
##			result['records'] = entities_by_id.values()
##		else:
##			ids = list(set([x['id'] for x in changes]))
##			result['records'] = api_find.fancyfind(entity_type, id=ids).records
##			print [r._thumbnail for r in result['records']]
##	return result
##
##def _update_raw(changes, columns, table, commit):
##	statements = []
##	for change in changes:
##		for k, value in change.items():
##			if k == 'id' or k.startswith('__'):# not in columns:
##				continue
##			if k in columns:
##				statement = ('UPDATE {tablename} SET '
##			                 '{column}="{value}" '
##			                 'WHERE id={id};').format(tablename=table.__tablename__,
##			                                          column=k, value=value,
##			                                          id=change['id'])
##			statements.append(statement)
##	print '\n'.join(statements)
##	if commit:
##		sqh.execute('\n'.join(statements))
##
##def _update_declarative(changes, entity_type, columns, result, commit, events):
##	ids = sorted(set([c['id'] for c in changes]))
##	query = api_find.fancyfind(entity_type, id=ids)
##	entities_by_id = dict((t.id,t) for t in query.records)
##
##	for change in changes:
##		for k, value in change.items():
##			if k == 'id' or k.startswith('__'):# not in columns:
##				continue
##			if k in columns:
##				print '%s\n%s\n%s\n' % (entity.code, value_orig, value)
##				ID = (entity.projectname, entity.link_type, entity.code)
##				setattr(entity, k, value)
##				#result['records'].append(entity)
##				result['columns'].append([entity.id, k, value_orig, value, ID])
##				result['changed'].setdefault(entity.id, {})
##				result['changed'][entity.id][k] = [value_orig, value, ID]
##			else:
##				result['unchanged'].append([entity.id, k, value_orig, ID])
##
##	if commit:
##		current_events_setting = qshot.sql.events.NO_EVENTS2
##		qshot.sql.events.NO_EVENTS2 = not events
##		_commit()
##		qshot.sql.events.NO_EVENTS2 = current_events_setting
##	return entities_by_id





"""
import os, sys, imp

x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)

import qshot.reader2 as r2
import qshot.api.find as api_find
from qrender import config as rconfig
import qshot.programs.rv.rv as qrv
from qshot import Path

_OPTIONS = {u'audio_offset': 0,
            u'format': u'proxy',
            u'fullscreen': False,
            u'play_audio': True,
            'playback_range': {},
            'max_width': 1280,
            'max_height': 720,
            u'quicktime': {u'auto_load': False,
                           u'auto_play': True,
                           u'loop': False,
                           u'play_audio': True,
                           u'play_with_quicktime': True,
                           u'play_with_rv': True},
            u'quicktime_in_rv': True,
            u'rvpush': u'set',
            u'session_beta': True}

def export_sequence_quicktimes(projectname, logfile):
	reload(r2)
	LOG = []
	seqs = api_find.fancyfind('Sequence', projectname='knutsen')
	jobs, playlists = [],[]
	for seq in seqs.raw:
##		if seq['code'] in ('q001.0','q002.0','q002.5','q003.0','q004.0'):
##			continue
		for step in ('layout','anim','render','comp','sim','date'):
			seqname = seq['code']

			if projectname=='knutsen':
				output = Path(('N:/knutsen/editorial/sequences/{seqname}/'
					          '{seqname}_{step}.mov').format(**locals()))
			else:
				raise Exception('projectname')

			#try:
			options, playlist = \
			    qrv.get_playlist_from_shotlist(None, [seq],
			                                   PAGE_TYPE='Sequence',
			                                   STEP_when_called_from_another_script=step,
			                                   OPTIONS=_OPTIONS)
##			except Exception as :
##				LOG.append('Skip %s %s' % (seqname, step))
##				print 'SKIP', seqname, step
##				continue
			playlists.append(playlist)
			version_dates = sorted([x['_version']['newest'] for x in playlist if x['_version']])
			if not version_dates:
				LOG.append('No versions: %s %s' % (seqname, step))
				print 'No versions on %s %s' % (seqname, step)
				continue
			if output.exists():
				if version_dates[-1] < output.modified().datetime:
					print 'Up to date: ',output
					LOG.append('Up to date: %s %s' % (seqname, step))
					continue
##				print output
##				print version_dates[-1].strftime('%Y-%m-%d %H.%M.%S')
##				print output.modified().datetime.strftime('%Y-%m-%d %H.%M.%S')
##			continue

			print 'CONVERT', output
			LOG.append('CONVERT: %s %s' % (seqname, step))
			rv = qrv.Rv(playlist,  outfps=24, **options)
			#session = rv.playlist.save_session()
			cmd = rv.playlist.rvio_command(output, tempname=False)

			job = submit_rvio_to_qube(cmd, seqname, projectname, step)
			jobs.append(job)

			LOG.append('Submitted: %i: %s' % (job['id'], cmd))
			print('Submitted: %i: %s' % (job['id'], cmd))

	logfile.write('\n'.join(LOG))
	return jobs

def submit_rvio_to_qube(cmd, seqname, projectname, step):
	ARGS = {
	    'name': '%s %s_%s (rvio) cron' % (projectname, seqname, step),
	    'cpus': 1,
	    'groups': 'rvio', # yeah yeah watev
	    'prototype': 'cmdline',
	    'priority': 40,
	    'reservations': 'host.processors=1+,global.rvio=1',
	    #'agenda':   None, # qb.genchunks(1, '1'), # don't split job
	    'package': {'-o':         cmd.output,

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
	                'executable':        cmd.executable,
	                'input':             'xxx',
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
	do_it('knutsen')
	sys.exit(0)
"""