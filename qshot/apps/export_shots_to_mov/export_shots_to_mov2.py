"""
TODO 2020:
dry_run
"""
from __future__ import print_function as _print_function
import time
import datetime as dt
import sys
sys.stdout.flush()

# -----------------------------------------------------------------------------
if __name__=='__main__':
	# set sys.path
	import os, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del imp, startup
# -----------------------------------------------------------------------------

import qshot
from qshot import Path
import qshot.api
import qshot.api.entitylist as _entitylist
import qshot.api as api
import qshot.api.movie as api_movie
import qshot.sql.model as m

import qshot.programs.rv.session as rvsession
import qshot.programs.rv.rv as rv
import qshot.programs.rv.qshot_playlist as qshot_playlist

import submit

import qshot.loggers2 as loggers
LOG = loggers.getLogger('qshot.apps.export_movie')
loggers.setLevel(1)
loggers.addSocketHandler()
#loggers.addStdoutHandler(LOG, '%(levelname)s: %(funcName)s/%(lineno)d: %(message)s')

##import logging
##ch = logging.StreamHandler(sys.stdout)
##ch.setLevel(logging.INFO)
###formatter = logging.Formatter('%(levelname)s %(funcName)s/%(lineno)d - %(message)s')
##formatter = logging.Formatter('%(funcName)s/%(lineno)d: %(message)s')
##ch.setFormatter(formatter)
##logging.getLogger().addHandler(ch)

if qshot.USERNAME=='jo.jurgens':
	LOG.debug('Connect to Wing')
	qshot.wing()

def FLUSH():
	sys.stdout.flush()

def PRINT(x):
	print(x)
	LOG._log(loggers.INFO, x, ())
	sys.stdout.flush()

FORMAT = 'proxy'
QUBE = True
BATCH = True
SAVE_ACTIVITY = False

_OPTIONS = {'audio_offset': 0,
            'format': FORMAT,
            #'fullscreen': False,
            'play_audio': True,
            'playback_range': {},
            'max_width': 1920,
            'max_height': 1080,
            'rvpush': 'set',
            'session_beta': True}

FLAGS = {
    'project': '',
    'steps': '',
    'seqs': '',
    'shots': '',
    'create_new': True,
    'update_changed': True,
    'overwrite_unchanged': False,
    'output_dir': '',
    'qube': QUBE,
    'execute_local': False
}


# generate one movie per version, with version number
##def get_versions(projectname, step, seqnames=None, shotnames=None):
##	"""Returns list of shots for given project, with 'latest_version' on each
##	shot set to the newest version or the given step. If requesting multiple
##	steps, returns multiple entries for the same shot - one for each step"""
##	#from qshot.api.entitylist import VersionList
##	tm = time.time()
##	if seqnames and shotnames:
##		raise qshot.exc.ArgumentError('seqnames and shotnames cant be used simultaneously')
##
##	filters = [['projectname','is',projectname],
##	           ['step', 'is', step],
##	           ['master','is',True]]
##
##	if seqnames:
##		filters.append(['seqname','is', seqnames])
##	elif shotnames:
##		filters.append(['shotname','is', shotnames])
##
##	versions = api._fnd('Version', filters)
##	versions
##
##	print('%i versions: %s sec' % (len(versions), round(time.time()-tm, 3)))
##
##	tm = time.time()
##	version_shots = versions.fetch_shots()
##	print('%i shots: %s sec' % (len(version_shots), round(time.time()-tm, 3)))
##
##	tm = time.time()
##	version_movies = versions.fetch_movies()
##	print('%i movies w shots: %s sec' % (len(version_movies), round(time.time()-tm, 3)))
##
##	# In order to use the rv functionality, we need to set the latest_version
##	# field on each shot, since that's the way it works with QshotWindow. Note
##	# that here may be multiple entries for some shots - each with their own
##	# version_latest, since there may be several versions for the same shot to
##	# convert
##
##	# 2015-10-14 - This is total crap - need to do this correctly for each step,
##	# as long as we're exporting master movies (one per step)
##	shots = []
##	for version in versions:
##		shot = version['shot'].copy()
##		version = version.copy()
##		shot['version_latest'] = version
##		shots.append(shot)
##
##	shots = _entitylist.ShotList()._inject_data(shots)
##	tasks = shots.fetch_tasks()
##	if shotnames: # If shotnames passe, filter out those that doent match. This is INCREDIBLY inefficient of course, but Im on a deadline here, so shut up
##		shots = [s for s in shots if s.code in shotnames]
##	FLUSH()
##	return shots

def get_shots(projectname, steps, seqnames=None, shotnames=None):
	"""Returns list of shots for given project, with 'latest_version' on each
	shot set to the newest version or the given step. If requesting multiple
	steps, returns multiple entries for the same shot - one for each step"""

	import qshot.reader_new as read
	tm = time.time()
	if seqnames and shotnames:
		raise qshot.exc.ArgumentError('seqnames and shotnames cant be used simultaneously')
	if isinstance(steps, basestring):
		steps = [steps]

	filters = [['projectname','is',projectname]]

	if seqnames:
		filters.append(['seqname','is', seqnames])
	elif shotnames:
		filters.append(['code','is', shotnames])

	tm = time.time()
	shots = api._fnd('Shot', filters)
	LOG.debug('Fetched %i shot%s: %s sec' % (len(shots), ['','s'][len(shots)>1],
	                                         round(time.time()-tm, 3)))

	shots_w_versions = []

	for step in steps:
		tm = time.time()
		print('')
		_found_versions, _found_shots = [], []
		###print('Step:'+step)
		_step_shots = [s.copy() for s in shots]
		read.add_master_version_to_shot(_step_shots, step, inject = True,
		                                show_selected_step_only = True,
		                                show_master_only = True,
		                                caller = 'export_shots_to_mov2')

		for s in _step_shots:
			##print('  Do %s on %s' % (step, s['code']))
			if s['version_latest']:
				##if s not in shots_w_versions:
				print('  Adding %s: %s' % (s['code'], s['version_latest']['code']))
				shots_w_versions.append(s)
				_found_versions.append(s['version_latest']['id'])
				_found_shots.append(s['id'])

		tm = round(time.time()-tm, 3)
		if _found_versions:
			count_versions, count_shots = len(_found_versions), len(set(_found_shots))
			PRINT('Found {count_versions} {step} versions on {count_shots} shots in {tm} seconds'
			      .format(**locals()))
		else:
			count_shots = len(shots)
			print('Found no {step} versions on {count_shots} shots in {tm} seconds'.format(**locals()))

	##for s in shots_w_versions:
	##	print('%s: %s' % (s['code'], s['version_latest']['code']))
	return shots_w_versions # print('\n'.join([s.code for s in shots_w_versions]))

def export_quicktime(entity_type,
                     entities,
                     output_dir = '',
                     create_new = True,
                     update_changed = True,
                     overwrite_unchanged = False,
                     qube = QUBE,
                     execute_local = False,
                     execute_local_main_thread = False,
                     error_callback = None,
                     playback_settings = _OPTIONS,
                     renderargs = None,
                     dry_run = False):

	# export_quicktime > do_submit  > submit_batch_command
	##print("""import qshot.apps.export_shots_to_mov)
	kwargs = locals().copy()
	kwargs.pop('entities')
	LOG.info('export_quicktime')
	PRINT(u"""
ex.export_quicktime('{etyp}', {ent_ids},
                 output_dir = '{output_dir}',
                 create_new = {create_new},
                 update_changed = {update_changed},
                 overwrite_unchanged = {overwrite_unchanged},
                 qube = {qube},
	             execute_local={execute_local}, execute_local_main_thread={execute_local_main_thread},
	             error_callback={error_callback}, playback_settings={playback_settings},
	             dry_run={dry_run}, renderargs={renderargs})"""
	       .format(etyp=entity_type, ent_ids=map(int, [x['id'] for x in entities]), **locals()))

	if not entities:
		if overwrite_unchanged:
			PRINT('ERROR: No shots specified. This may be because there are no '
			      'versions with given step on any of the shots')
		else:
			PRINT('Everything up to date')
		return {'new': [], 'update': [], 'same': []}

	del(entity_type, create_new, update_changed, overwrite_unchanged, qube,
	    error_callback, playback_settings)
	NEW, SAME, UPDATE, ACTIVITY = [],[],[],[]

	# init ProjectPaths - gives us the path to write each shot quicktime to
	import qshot.projectpaths.projectpaths as prp
	prpaths = prp.ProjectPaths(entities[0]['projectname'],
	                           projectdir=entities[0]['project']['path_root'])

	for i, entity in enumerate(entities):
		"""
		The version is set on each shot as 'version_latest'. This will be the
		newest version of given step (or any step, if step is set to Date). This
		uses the same code as what is used to decide which version is displayed in
		QshotGui's shotlist"""
		_get_rv_session(entity, output_dir,
		                NEW, SAME, UPDATE, ACTIVITY,
		                kwargs['playback_settings'],
		                prpaths)

	# do submit to qube
	did_what = []
	projectname = entities[0].projectname
	project_id = entities[0].project_id

	if NEW:
		print('\nCREATE NEW MOVIES:\n  ' +
	          '\n  '.join(['%s > %s' % (x['version_code'],x['movie']) for x in NEW]))
	if UPDATE:
		print('\UPDATE MOVIES\n  ' +
	          '\n  '.join(['%s > %s' % (x['version_code'],x['movie']) for x in UPDATE]))
	if SAME:
		print('\nOVERWRITE MOVIES\n  ' +
	          '\n  '.join(['%s > %s' % (x['version_code'],x['movie']) for x in UPDATE]))

	print('-' * 100)

	if kwargs.get('execute_local'):
		movs = []
		if NEW and kwargs['create_new']:
			movs.extend(NEW)
		if UPDATE and kwargs['update_changed']:
			movs.extend(UPDATE)
		if SAME and kwargs['overwrite_unchanged']:
			movs.extend(SAME)

		if not movs:
			PRINT('Nothing to do here')
			return
		else:
			PRINT('Execute on local machine')
			do_submit('execute_local', projectname, project_id,
			          entries=movs, qube=False, execute_local=True,
			          execute_local_main_thread=execute_local_main_thread,
			          dry_run=dry_run)
	else:
		# FixMe: Is there any reason why we're submitting update, new and
		# overwrite as separate jobs - other than showing what it is in the Job Name?
		LOG.info('Submit to Qube')

		args = {
		    'projectname': projectname,
		    'project_id': project_id,
		    'qube': QUBE,
		    'renderargs': renderargs,
		    'dry_run': dry_run
		}
		if NEW and kwargs['create_new']: # QUBE SUBMIT NEW
			do_submit('create', entries=NEW, **args)
			for x in NEW:
				did_what.append('NEW '+x['movie'])

		if UPDATE and kwargs['update_changed']: # QUBE SUBMIT UPDATE
			do_submit('update', entries=UPDATE, **args)
			for x in UPDATE:
				did_what.append('UPDATE '+x['movie'])

		if SAME and kwargs['overwrite_unchanged']: # QUBE SUBMIT OVERWRITE
			do_submit('overwrite', entries=SAME, **args)
			for x in SAME:
				did_what.append('OVERWRITE '+x['movie'])

	if SAVE_ACTIVITY:
		m.Activity.commit()

	result = {'new': NEW, 'update': UPDATE, 'same': SAME}

	if kwargs.get('execute_local'):
		if kwargs['create_new']:
			print('Creating %i new movies' % len(result['new']))
		if kwargs['update_changed']:
			print('Updating %i outdated movies' % len(result['update']))
		if kwargs['overwrite_unchanged']:
			print('Re-rendering %i identical movies' % len(result['same']))

		if not execute_local_main_thread:
			print('Running local jobs in separate process. You can close this window now')
	else:
		print('\n'.join(did_what))
		print('-'*80)
		if kwargs['create_new']:
			print('Created %i new movies' % len(result['new']))
		if kwargs['update_changed']:
			print('Updated %i outdated movies' % len(result['update']))
		if kwargs['overwrite_unchanged']:
			print('Resubmitted %i identical movies' % len(result['same']))
		FLUSH()

	return result

def _get_rv_session(entity, output_dir,
                    NEW, SAME, UPDATE, ACTIVITY,
                    playback_settings, prpaths):
	# Todo: separate Rvio and date check functionality
	version = entity['version_latest']

	# Frames per second hack, oh my
	if entity['tagstr'] and 'fps:' in entity['tagstr']:
		try:
			fps = int(entity['tagstr'].split('fps:')[-1].split('#')[0])
		except:
			# log error
			fps = qshot.constants.FPS_DEFAULT
	else:
		try:
			fps = entity['project']['fps'] or qshot.constants.FPS_DEFAULT
		except:
			fps = qshot.constants.FPS_DEFAULT
			print('WARNING: fps has not been set on project in Qshot. Using default value (%i)' % fps)

	if fps != qshot.constants.FPS_DEFAULT:
		LOG.debug('Set fps to %s' % fps)

	options, playlist = qshot_playlist.get_playlist_from_shotlist(None, [entity],
	                                                              PAGE_TYPE='Shot',
	                                                              OPTIONS=playback_settings)

	LOG.nag2('    Get Rv session for %s' % entity['code'])
	session = rv.Rv(playlist,
	                rvpush_operation = 'set',
	                rvpush_tag = str(int(time.time())),
	                outfps = fps,
	                force_size_hack = None,
	                **options)
	##	session.play()

	outpath = _get_movie_path(version, entity, prpaths)
	if output_dir:
		outpath = Path(output_dir, outpath.name)

	MAX_SIZES = { # this belongs somewhere else of course'
	    'traktorbanen': (1440, 812),
	    'solan3': {
	        'comp': (1998, 1080),
	        'denoise': (2103, 1401),
	        'cleanup':  (2103, 1401)},
	    'kardemommeby': {
	        # will need to update these numbers
	        'shoot': (2048, 1366),
	        'plate': (2048, 1366),
	        'block': (2172, 910),
	        'anim': (2172, 910),
	    }}

	max_width, max_height = None, None
	if version.projectname in MAX_SIZES:
		if isinstance(MAX_SIZES[version.projectname], (list, tuple)):
			max_width = MAX_SIZES[version.projectname][0]
			max_height = MAX_SIZES[version.projectname][1]
		elif version.step in MAX_SIZES[version.projectname]:
			max_width = MAX_SIZES[version.projectname][version.step][0]
			max_height = MAX_SIZES[version.projectname][version.step][1]

	cmd = session.get_command(outpath, max_width=max_width, max_height=max_height,
 	                          outfps=fps, env_vars=True)

	entry = {'version_code': version['code'],
	         'version_id': version['id'],
	         'shot_code': entity['code'],
	         'shot_id': entity['id'],
	         'movie': outpath,
	         'movie_date': None,
	         'command': cmd,
	         'delete_existing': False,
	         'fps': fps,
	         'hello': '0w3i0w3iow3i',
	         'edit_info': version.edit_info()}

	# add to NEW, UPDATE or SAME, depending on whether file exists etc
	if not outpath.exists():
		LOG.nag('    Add NEW entry: %s' % outpath)
		entry['operation'] = 'create'
		NEW.append(entry)
	else:
		entry['movie_date'] = outpath.modified().datetime
		if outpath.modified().datetime < version['newest']:
			LOG.nag('    Add UPDATE entry: %s' % outpath)
			entry['operation'] = 'update'
			UPDATE.append(entry)
		else:
			LOG.nag('    Add OVERWRITE entry: %s' % outpath)
			entry['operation'] = 'overwrite'
			SAME.append(entry)

def _get_movie_path(version, entity, prpaths):
	step = version['step']
	if entity['projectname']=='hakkebakke' and step in ('denoise','cleanup'):
		step = 'comp'
	outpath = prpaths.get('movie_shot',
	                      seqname=entity['seqname'],
		                  shotname=entity['code'],
	                      step=step)
	LOG.nag2('    Output path: %s' % outpath)
	return outpath

def do_submit(what, projectname, project_id, entries, qube=QUBE,
              execute_local=False, execute_local_main_thread=False,
              renderargs=None, dry_run=False):
	# export_quicktime > do_submit  > submit_batch_command
	TEXT = []
	PATHS = []
	BATCH_COMMANDS = []
	now = dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')

	for entry in entries:
		Path(entry['movie']).parent.mkdir()
		batch_entry = entry.copy()
		for k in ('command','movie'):#,'movie_date'):
			batch_entry[k] = str(batch_entry[k])
		del(batch_entry['edit_info'])
		BATCH_COMMANDS.append(batch_entry)
		entry.update({'qube_id': '?', 'qube_submit_date': '?'})

		text = ('{edit_info}'
	            '\n\tversion/shot id:    {version_id}/{shot_id}'
	            '\n\tmovie:              {movie}'
	            '\n\tcommand:            {command}'
	            '\n\tqube:               id: {qube_id} - date: {qube_submit_date}')\
		    .format(**entry)
		TEXT.append(text)

##	text = '\n'.join([e['movie'] for e in entries])
	text += '\n\n' + '\n\n'.join(TEXT)
	print( text)
	FLUSH()
	if SAVE_ACTIVITY:
		args = {'projectname': projectname,
			    'what': what, 'What': what.capitalize(),
			    'now': now,
			    'count': len(entries),
			    's': ['','s'][len(entries)>1],
			    'username': qshot.LoggedInUser.name.capitalize()}

		code = 'quicktime_{what}-{projectname}-{now}'.format(**args)
		name = '{What} {count} Quicktime{s} ({projectname})'.format(**args)
		description = ('{username} submitted {count} Quicktime '
			           '{what} job{s} on {projectname}').format(**args)

		if dry_run:
			print("Save Actvity - name='{name}', group='{group}', description='{description}'".format(**locals()))
		else:
			activity = m.Activity(code        = code,
	                          name        = name,
	                          group       = 'quicktime',
	                          text        = text,
	                          #data        = entries,
	                          description = description,
	                          project_id  = project_id,
	                          projectname = projectname)

	# SUBMIT BATCH JOB ---------------------------------------------------------
	LOG.debug('Call submit_batch_command')
	batchfile, job = submit.submit_batch_command(what, projectname,
                                                 entries = BATCH_COMMANDS,
	                                             qube = qube,
	                                             execute_local = execute_local,
	                                             execute_local_main_thread = execute_local_main_thread,
                                                 renderargs = renderargs,
	                                             dry_run = dry_run)
	if SAVE_ACTIVITY and not dry_run:
		if job:
			activity.description += ' (Qube id: %i)' % job['id']
		else:
			activity.description += ' (Run locally)'
		activity.add_to_session()
		activity.commit()


def main(project, steps, seqs=None, shots=None,
         create_new = FLAGS['create_new'],
         update_changed = FLAGS['update_changed'],
         overwrite_unchanged = FLAGS['overwrite_unchanged'],
         output_dir = FLAGS['output_dir'],
         execute_local = FLAGS['execute_local'],
         execute_local_main_thread = False,
         dry_run = False,
         **swallow):
	""" :

	    from qshot.apps.export_shots_to_mov import export_shots_to_mov2 as ex
	    ex.main('2020_partnertrailer',
	            'anim,layout,render,light,cache_anim,comp,block'.split(','),
	            seqs=None,
	            shots=('q001.0_s001.0','q001.0_s005.0'),#q001.0_s019.0,q001.0_s010.0,q001.0_s012.0,q001.0_s014.0,q001.0_s004.0,q001.0_s018.0,q001.0_s007.0,q001.0_s009.0,q001.0_s003.0,q001.0_s006.0,q001.0_s011.0,q001.0_s017.0,q001.0_s013.0,q001.0_s002.0,q001.0_s015.0,q001.0_s016.0,q001.0_s008.0,q001.0_s020.0'.split(','),
	            create_new = True,
	            update_changed = True,
	            overwrite_unchanged = False,
	            #output_dir = FLAGS['output_dir'],
	            #qube = FLAGS['qube'],
	            execute_local = True,
	            execute_local_main_thread = True,
	            dry_run = dry_run
	            )
	"""

	# FixMe: The qube and execute_local arguments are a bit of a mess.
	# When running local job, we'll still use qube=True, as the code for
	# none-qube jobs is outdated"""
	qube = True
	if isinstance(shots, basestring):
		shots = [shots]

	print('-'*200)
	message = ("""import qshot.apps.export_shots_to_mov.export_shots_to_mov2 as ex
ex.main(project = '{project}',
        steps = {steps},
        seqs = {seqs},
        shots = {shots},
        output_dir = '{create_new}',
        create_new = {create_new},
        update_changed = {update_changed},
        overwrite_unchanged = {overwrite_unchanged},
        qube = {qube})\n""".format(**locals()))
	print(message)
	##for line in message.split('\n'):
	##	LOG.nag(line)

	shotrecords = get_shots(project, steps, seqs, shots)
	if 'animatic' in steps and project=='sabeltann':
		LOG.debug('Cheap hack for submitting Avid codec animatic')
		puters = ['hallofframe', 'justinbieber01', 'rb11', 'rb13', 'rb14', 'rb16', 'rb17', 'rb19', 'rb20', 'rb22', 'rb23',
		          'rb25', 'rb26', 'rb28', 'rws02', 'rws04', 'sm01', 'stasjon100', 'stasjon102', 'stasjon103',
		          'stasjon104', 'stasjon106', 'stasjon109', 'stasjon110', 'stasjon112', 'stasjon113', 'stasjon49',
		          'stasjon52', 'stasjon53', 'stasjon58', 'stasjon64', 'stasjon68', 'stasjon70', 'stasjon71', 'stasjon73',
		          'stasjon75', 'stasjon76', 'stasjon77', 'stasjon79', 'stasjon80', 'stasjon82', 'stasjon83', 'stasjon85',
		          'stasjon88', 'stasjon89', 'stasjon91', 'stasjon92', 'stasjon94', 'stasjon96', 'stasjon97', 'stasjon98']

		# I HATE YOU: 'rws07',
		import qshot.programs.qube._qb as qb
		available = sorted([x['name'].lower() for x in qb.hostinfo()])
		puters = [x for x in puters if x in available]

		renderargs = {
		    'hosts': ','.join(puters),
		    'groups': '',
		    'omitgroups': '',
		    'package': {'#boing': 'custom args hey bollalooba'}
		}
	else:
		renderargs = {}

	# test arg order:
	##export_quicktime('Shot', 'shotrecords', 'output_dir',
    ##                      'create_new', 'update_changed', 'overwrite_unchanged',
    ##                      'qube', 'execute_local',  renderargs = 'renderargs')

	result = export_quicktime('Shot', shotrecords, output_dir,
	                          create_new, update_changed, overwrite_unchanged,
	                          qube = qube,
	                          execute_local = execute_local,
	                          execute_local_main_thread = execute_local_main_thread,
	                          renderargs = renderargs,
	                          dry_run=dry_run)
	return result

	# Quick'n dirty hack to test which machines can render DNxHR
	##from qshot.api import find
	##comps = find('Computer', [['comprank_group','is_not', 0]],
	##             order_by=[('comprank_group', 'desc')])
	##for puter in comps:
	##	puter = puter['code']
	##		renderargs = {
	##			'hosts': str(puter),
	##			'name': 'rvio test avid codec - %s' % puter,
	##			'groups': '',
	##			'omitgroups': '',
	##			'package': {'#boing': 'custom args hey bollalooba'}
	##		}
	##		try:
	##			result = export_quicktime('Shot', shotrecords, output_dir,
	##				                      create_new, update_changed, overwrite_unchanged,
	##				                      batch, qube,
	##				                      renderargs = renderargs,
	##				                      extra_rv_args_hack = {'movie_name': str(puter)})
	##		except Exception as err:
	##			print( err)


# -project knutsen2 -steps anim,render,comp,preview -shots q017.0_s002.0,q017.0_s005.0,q017.0_s004.0 -overwrite_unchanged True -output_dir -update_changed True -execute_local False -create_new True

if __name__=='__main__':
	if qshot.DEV:
		qshot.wing()
	print('-'*80)
	LOG.info(' '.join(sys.argv))
	print(sys.argv)
	print('" "'.join(sys.argv))
	print('-'*80)
	FLUSH()

	import argparse
	parser = argparse.ArgumentParser()
	for flag, default in FLAGS.items():
		parser.add_argument('-'+flag, nargs='?', default=default)
	flags = parser.parse_args().__dict__

	for k, v in flags.items():
		if v=='True':
			flags[k] = True
		if v=='False':
			flags[k] = False

	for k in ('seqs', 'shots', 'steps'):
		if flags[k]:
			flags[k] = flags[k].replace(' ', '').split(',')
	print(' '.join(sys.argv))
	import pprint
	pprint.pprint(flags)
	result = main(**flags)


"""
['C:\\qvisten_pipeline\\qshot-dev\\qshot\\apps\\export_shots_to_mov\\export_shots_to_mov2.py',
 '-project',
 'knutsen2',
 '-steps',
 'comp',
 '-shots',
 'q017.0_s002.0,q017.0_s003.0,q017.0_s004.0,q017.0_s005.0,q017.0_s006.0,q017.0_s007.0',
 '-overwrite_unchanged',
 'False',
 '-output_dir',
 '-update_changed',
 'True',
 '-execute_local',
 'False',
 '-create_new',
 'True']
"""
#  -project kardemommeby -steps block -shots q065.3_s004.0 -overwrite_unchanged True -update_changed True -execute_local True -create_new "True"
"""
-project kardemommeby -steps block -shots q065.0_s000.5,q065.0_s001.0,q065.0_s002.0,q065.0_s003.0,q065.0_s003.5,q065.0_s004.0,q065.0_s004.5,q065.0_s007.0,q065.0_s008.0,q065.0_s009.0,q065.0_s010.0,q065.0_s011.0,q065.0_s012.0,q065.0_s013.0,q065.0_s014.0,q065.0_s015.0,q065.0_s015.1,q065.0_s015.3,q065.0_s015.5,q065.0_s016.0,q065.0_s017.0,q065.0_s019.0,q065.0_s019.3,q065.0_s019.5,q065.0_s019.7,q065.0_s020.0,q065.0_s021.0,q065.0_s021.3,q065.0_s021.5,q065.0_s021.7,q065.0_s022.0,q065.0_s023.0,q065.0_s024.0,q065.0_s025.0,q065.0_s026.0,q065.0_s027.0,q065.3_s001.0,q065.3_s002.0,q065.3_s003.0,q065.3_s004.0,q065.3_s004.5,q065.3_s005.0,q065.3_s006.0,q065.3_s007.0,q065.3_s009.0,q065.3_s010.0,q065.3_s011.0,q065.3_s012.0,q065.3_s014.0,q065.7_s021.0,q065.7_s022.0,q065.7_s023.0,q065.7_s024.0,q065.7_s025.0,q065.7_s026.0,q065.7_s027.0,q065.7_s029.0,q065.7_s030.0,q065.7_s031.0,q065.7_s032.0,q065.7_s033.0,q065.7_s034.0,q065.7_s035.0,q065.7_s036.0,q065.7_s037.0,q065.7_s038.0,q065.7_s039.0,q065.7_s040.0,q065.7_s040.5,q065.7_s041.0,q065.7_s041.5,q065.7_s042.0,q065.7_s043.0,q065.7_s045.0,q065.7_s046.0,q065.7_s047.0,q065.7_s048.0,q065.7_s049.0,q065.7_s050.0,q065.7_s051.0,q065.7_s052.0,q065.7_s053.0,q065.7_s054.0,q065.7_s055.0,q065.7_s056.0,q065.7_s057.0,q065.7_s058.0,q065.7_s059.0,q065.7_s060.0,q065.7_s062.0,q065.7_s063.0,q065.7_s064.0,q065.7_s064.5,q065.7_s064.7,q065.7_s065.0,q065.7_s066.0,q065.7_s066.3,q065.7_s066.7,q065.7_s067.0,q065.7_s068.0,q065.7_s068.2,q065.7_s068.3,q065.7_s068.4,q065.7_s068.6,q065.7_s068.7,q065.7_s068.8,q065.7_s069.0,q065.7_s069.2,q065.7_s069.4,q065.7_s069.6,q065.7_s069.8,q065.7_s070.0,q065.7_s070.1,q065.7_s070.2,q065.7_s071.0,q065.7_s072.0,q065.7_s073.0 -overwrite_unchanged True -update_changed True -execute_local False -create_new True
"""