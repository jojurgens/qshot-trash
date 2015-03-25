import time
import qshot
import qshot.api.entitylist as _entitylist
#from qshot.api.find import find
from qshot.api._base import check_unique_code, merge_one_to_many, _merge_one_to_one_MOTHERFUCKER1
import qshot.api.find as api_find
import qshot.api.movie as api_movie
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



def add_timeout(args):
	args.update({
	    'callbacks': [{'language': 'qube',
	                   'triggers': 'timeout-work-self-*',
	                   'code': 'fail-work-self'}],
	    'agendatimeout': 1
	    })



if __name__=='__main__':
	{'cpus': 1,
	 'groups': 'rvio',
	 'name': 'solan2-q063.0_s002.0_comp_v001-(rvio)',
	 'package': {'-codec': 'avc1',
		         '-o': 'c:\\qvisten\\solan2\\editorial\\sequences\\q063.0\\shots\\comp\\q063.0_s002.0_comp_v001.mov',
		         '-outfps': 24,
		         '-outgamma': 0.8,
		         '-outres': ' -resize 1280 0 ',
		         '-quality': 0.9,
		         '-rthreads': 6,
		         '-v': 1,
		         'cmdline': '"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe" [ "C:\\qvisten\\solan2\\footage\\q063.0\\shots\\q063.0_s002.0\\output_comp\\v001\\q063.0_s002.0_v001_%04d.jpg" 1-70 "C:/qvisten/solan2/editorial/sequences/q063.0/audio/shots/q063.0_s002.0_v001.wav" ]  -outfps 24  -codec "avc1"  -quality 0.9  -outgamma 0.8  -rthreads 6  -resize 1280 0   -v  -o "c:\\qvisten\\solan2\\editorial\\sequences\\q063.0\\shots\\comp\\q063.0_s002.0_comp_v001.mov"',
		         'rangeExecution': 'individual',
		         'regex_errors': "^\\b(Error: SystemExit: 1|Error: Exception:|Error: RuntimeError:|Invalid flag: -)\n^.*\\b(can't get rvio or rv license|No plugin found can read|QTNewDataReferenceFromFullPathCFString() failed|No files in sequence|No matching license,|Out of memory|Please install Apple QuickTime|Failed to execute Python script|ArnoldError|AssertionError|AttributeError|EnvironmentError|FloatingPointError|IOError|ImportError|IndexError|LookupError|NameError|NotImplementedError|OSError|StandardError|SyntaxError|SystemError|SystemExit|TypeError|ValueError|WindowsError)",
		         'regex_highlights': 'writing frame',
		         'regex_outputPaths': '^Writing (.*mov)$',
		         'simpleCmdType': 'RV (rvio)'},
	 'priority': 40,
	 'prototype': 'cmdline',
	 'reservations': 'host.processors=1+,global.rvio=1'}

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
	    'callbacks': [{'language': 'qube',
	                   'triggers': 'timeout-work-self-*',
	                   'code': 'fail-work-self'}],
	    'agendatimeout': 6,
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
	                'executable':        cmd.executable,
	                'input':             '[%s]' % cmd.split('[ ')[1].split(' ]')[0],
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
	#add_timeout(ARGS)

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
	api_movie._sync_movies_versions(projectname, step)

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
	if PROJECT=='solan2':
		api_movie._sync_movies_versions('solan2', 'shoot')
	update_movies(PROJECT, STEP)
