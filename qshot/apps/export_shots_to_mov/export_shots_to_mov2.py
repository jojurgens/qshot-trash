import time
import datetime as dt
import sys

print '  '.join(sys.argv)
sys.stdout.flush()

# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp,time
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------


##sys.path.append(r'C:\qvisten_pipeline\qshot\external')
##import argparse
##
##parser = argparse.ArgumentParser(description='Submit your shit.')
##parser = argparse.ArgumentParser(prog='Submit Your Shit')
##parser.add_argument('-project')
##parser.add_argument('--seqs')
##parser.parse_args('-project'.split())
##parser.parse_args('--seqs'.split())
##
##
##args = parser.parse_args()
##print(args.accumulate(args.integers))
##argparse


def FLUSH():
	sys.stdout.flush()
def PRINT(x):
	print(x)
	FLUSH()

import qshot
import qshot.api
qshot.api.RETURN_TYPE = 2
import qshot.apps.export_shots_to_mov.submit as submit
FLUSH()
import qshot.api.entitylist as _entitylist
FLUSH()
#from qshot.api.find import find
import qshot.api as api
import qshot.api.movie as api_movie
import qshot.sql.model as m

import qshot.apps.export_movie.output_paths as outpaths
import qshot.programs.rv.session as rvsession
import qshot.programs.rv.rv as rv
from qshot import Path

FORMAT = 'proxy'
QUBE = True
BATCH = True

_OPTIONS = {'audio_offset': 0,
            'format': FORMAT,
##            'fullscreen': False,
            'play_audio': True,
            'playback_range': {},
            'max_width': 1280,
            'max_height': 720,
            'rvpush': 'set',
            'session_beta': True}


# generate one movie per version, with version number
##def get_shots(projectname, step, seqnames=None, shotnames=None):
##	"""Returns list of shots for given project, with 'latest_version' on each
##	shot set to the newest version or the given step. If requesting multiple
##	steps, returns multiple entries for the same shot - one for each step"""
##	#from qshot.api.entitylist import VersionList
##	tm = time.time()
##	if seqnames and shotnames:
##		raise qshot.ArgumentError('seqnames and shotnames cant be used simultaneously')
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
##	versions = api.find('Version', filters)
##	versions
##
##	print '%i versions: %s sec' % (len(versions), round(time.time()-tm, 3))
##
##	tm = time.time()
##	version_shots = versions.fetch_shots()
##	print '%i shots: %s sec' % (len(version_shots), round(time.time()-tm, 3))
##
##	tm = time.time()
##	version_movies = versions.fetch_movies()
##	print '%i movies w shots: %s sec' % (len(version_movies), round(time.time()-tm, 3))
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
		raise qshot.ArgumentError('seqnames and shotnames cant be used simultaneously')
	if isinstance(steps, basestring):
		steps = [steps]

	filters = [['projectname','is',projectname]]

	if seqnames:
		filters.append(['seqname','is', seqnames])
	elif shotnames:
		filters.append(['code','is', shotnames])

	tm = time.time()
	shots = api.find('Shot', filters)
	PRINT('Fetched %i shot%s: %s sec' % (len(shots), ['','s'][len(shots)>1],
	                                     round(time.time()-tm, 3)))

	tm = time.time()
	shots_w_versions = []
	for step in steps:
		_found = 0
		_step_shots = [s.copy() for s in shots]
		read.add_master_version_to_shot(_step_shots,
		                                step,
		                                inject=True)

		for s in _step_shots:
			if s.version_latest:
				shots_w_versions.append(s)
				_found += 1
			else:
				s # breakpoint


		PRINT('Found %i %s versions on %i shots in %s sec' % (_found, step, len(shots),
		                                                    round(time.time()-tm, 3)))

	return shots_w_versions

def export_quicktime(entity_type,
                     entities,
                     output_dir = '',
                     create_new = True,
                     update_changed = True,
                     overwrite_unchanged = False,
                     batch = BATCH,
                     qube = QUBE,
                     error_callback = None,
                     playback_settings = _OPTIONS, ):
	#print """import qshot.apps.export_shots_to_mov
	kwargs = locals().copy()
	kwargs.pop('entities')
	prnt = dict((k, kwargs[k]) for k in ('entity_type batch qube create_new '
	                                     'update_changed overwrite_unchanged').split(' '))
	prnt['entities'] = '<%i entities>' % len(entities)
	PRINT('\nexport_quicktime(**%s)' % prnt)

	if batch is None:
		batch = len(entities)>1

	if not entities:
		if overwrite_unchanged:
			print ('ERROR: No shots specified. This may be because there are no '
			       'versions with given step on any of the shots')
		else:
			print 'Everything up to date'
		return {'new': [], 'update': [], 'same': []}

	del(entity_type, create_new, update_changed, overwrite_unchanged, batch, qube,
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
		_get_rvio_command_AND_check_date(entity, output_dir,
		                                 NEW, SAME, UPDATE, ACTIVITY,
		                                 kwargs['playback_settings'],
		                                 prpaths)


	# do submit to qube
	did_what = []
	projectname = entities[0].projectname
	project_id = entities[0].project_id

	if NEW:
		print '\nNEW\n', '\n'.join(['%s > %s' % (x['version_code'],x['movie']) for x in NEW])
	if NEW:
		print '\nUPDATE\n', '\n'.join(['%s > %s' % (x['version_code'],x['movie']) for x in UPDATE])

	if not kwargs['qube']:
		movs = []
		if NEW and kwargs['create_new']:
			movs.extend(NEW)
		if UPDATE and kwargs['update_changed']:
			movs.extend(UPDATE)
		if SAME and kwargs['overwrite_unchanged']:
			movs.extend(SAME)
		# SUBMIT BATCH
		do_submit('batch', projectname, project_id, movs)
	else:
		if NEW and kwargs['create_new']:
			# QUBE SUBMIT NEW
			do_submit('create', projectname, project_id, NEW,
				      kwargs['batch'], kwargs['qube'])
			for x in NEW:
				did_what.append('NEW '+x['movie'])

		if UPDATE and kwargs['update_changed']:
			# QUBE SUBMIT UPDATE
			do_submit('update', projectname, project_id, UPDATE,
				      kwargs['batch'], kwargs['qube'])
			for x in UPDATE:
				did_what.append('UPDATE '+x['movie'])

		if SAME and kwargs['overwrite_unchanged']:
			# QUBE SUBMIT OVERWRITE
			do_submit('overwrite', projectname, project_id, SAME,
				      kwargs['batch'], kwargs['qube'])
			for x in SAME:
				did_what.append('OVERWRITE '+x['movie'])

	m.Activity.commit()
	result = {'new': NEW, 'update': UPDATE, 'same': SAME}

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


def _get_rvio_command_AND_check_date(entity, output_dir,
                                     NEW, SAME, UPDATE, ACTIVITY,
                                     playback_settings, prpaths):
	# Todo: separate Rvio and date check functionality
	version = entity['version_latest']

##	if entity['projectname'] == 'solan2' and 'q200.0' in entity['code']:
##		return
	if entity['projectname'] == 'solan3' and entity['status'] in ('hld','omt'):
		# goddamn solan3 animatic hack - use hook for this
		return
	if 'q666' in entity['code']:
		return

	if entity['projectname'] in ('solan2','odd','hakkebakke'):
		# what if its denoise, oh my
		force_size_hack = (1280,0)
	else:
		force_size_hack = None
##		elif entity['projectname'] == 'knutsen':
##			force_size_hack = (1440,0)

	# goddamn fps hack
	fps = 25 if ('olsenbanden'  in entity['projectname']
	            or 'kongsberg' in entity['projectname']
	            or 'knerten4'  in entity['projectname']) else 24

	options, playlist = rv.get_playlist_from_shotlist(None, [entity],
	                                                  PAGE_TYPE='Shot',
	                                                  OPTIONS=playback_settings)
	session = rv.Rv(playlist,
	                rvpush_operation = 'set',
	                rvpush_tag = str(int(time.time())),
	                outfps = fps,
	                force_size_hack = force_size_hack,
	                **options)
	##	session.play()

	outpath = _get_movie_path(version, entity, prpaths)
	if output_dir:
		outpath = Path(output_dir, outpath.name)

	cmd = session.get_command(outpath, max_width=1280, max_height=720, outfps=fps)

	entry = {'version_code': version['code'],
	         'version_id': version['id'],
	         'shot_code': entity['code'],
	         'shot_id': entity['id'],
	         'movie': outpath,
	         'movie_date': None,
	         'command': cmd,
	         'edit_info': version.edit_info()}

	# add to NEW, UPDATE or SAME, depending on whether file exists etc
	if not outpath.exists():
		NEW.append(entry)
	else:
		entry['movie_date'] = outpath.modified().datetime
		if outpath.modified().datetime < version['newest']:
			UPDATE.append(entry)
		else:
			SAME.append(entry)

def _get_movie_path(version, entity, prpaths):
	step = version['step']
	if entity['projectname']=='hakkebakke' and step in ('denoise','cleanup'):
		step = 'comp'
	outpath = prpaths.get('movie_shot',
	                      seqname=entity['seqname'],
		                  shotname=entity['code'],
	                      step=step)
	return outpath


def do_submit(what, projectname, project_id, entries, batch=BATCH, qube=QUBE):
	TEXT = []
	PATHS = []
	now = dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')

	if batch or not qube:
		BATCH_COMMANDS = []
	for entry in entries:
		Path(entry['movie']).parent.mkdir()
		if not batch and qube:
			# SUBMIT NONE-BATCH JOB --------------------------------------------
			job = submit.submit_rvio_to_qube(projectname, entry['command'])

			entry.update({
		        'qube_id': job['id'],
		        'qube_submit_date': now})
		else:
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
	print text
	FLUSH()

	args = {'projectname': projectname, 'what': what, 'What': what.capitalize(),
	        'now': now, 'count': len(entries), 's': ['','s'][len(entries)>1],
	        'username': qshot.LoggedInUser.name.capitalize()}

	code = 'quicktime_{what}-{projectname}-{now}'.format(**args)
	name = '{What} {count} Quicktime{s} ({projectname})'.format(**args)
	description = ('{username} submitted {count} Quicktime '
	               '{what} job{s} on {projectname}').format(**args)

##	activity = m.Activity(code        = code,
##                          name        = name,
##	                      group       = 'quicktime',
##                          text        = text,
##                          #data        = entries,
##		                  description = description,
##                          project_id  = project_id,
##                          projectname = projectname)

	# SUBMIT BATCH JOB ---------------------------------------------------------
	if batch or not qube:
		batchfile, job = submit.submit_batch_command(what, projectname, qube, BATCH_COMMANDS)

##		activity.description += ' (Qube id: %i)' % job['id']
##	activity.add_to_session()
##	activity.commit()


def main(project, steps, seqs=None, shots=None,
         create_new=True, update_changed=True, overwrite_unchanged=True,
         output_dir = '',
         batch=BATCH, qube=QUBE):
	if project=='odd':
		for i,step in enumerate(steps):
			if step=='light':
				steps[i] = 'render'

	if isinstance(shots, basestring):
		shots = [shots]

	PRINT('-'*200)
	PRINT("""import qshot.apps.export_shots_to_mov.export_shots_to_mov2 as ex
ex.main(project = '{project}',
        steps = {steps},
        seqs = {seqs},
        shots = {shots},
        output_dir = '{create_new}',
        create_new = {create_new},
        update_changed = {update_changed},
        overwrite_unchanged = {overwrite_unchanged},
        qube = {qube})\n""".format(**locals()))

	shotrecords = get_shots(project, steps, seqs, shots)

	result = export_quicktime('Shot', shotrecords, output_dir,
	                          create_new, update_changed, overwrite_unchanged,
	                          batch, qube)
	return result


# odd  layout  x  x  True  True  False
if __name__=='__main__':
	print sys.argv
	print '-'*80
	FLUSH()
	if 0:
		# edit these arguments to run manually
		PROJECT = 'odd'
		STEPS = ['layout']
		SEQNAMES = []
		SHOTNAMES = []
		result = main(PROJECT, STEPS, SEQNAMES, SHOTNAMES)
	else:
		# when am i going to learn argparse?
		#if len(sys.argv)==2:
		args = eval(sys.argv[1])
		result = main(**args)
##		else:
##			project, steps, seqs, shots, create, update, overwrite = sys.argv[1:]
##			create = create in ('1','True')
##			update = update in ('1','True')
##			overwrite = overwrite in ('1','True')
##			outdir = ''
##			if args:
##				args.split('=')
##			steps = [x.strip() for x in steps.split(',')]
##			if seqs=='x':
##				seqs = []
##			else:
##				seqs  = [x.strip() for x in seqs.split(',')]
##			if shots=='x':
##				shots = []
##			else:
##				shots = [x.strip() for x in shots.split(',')]
##
##			result = main(project, steps, seqs, shots, create, update, overwrite)

"""
C:\qvisten_pipeline\qshot_beta\qshot\apps\export_shots_to_mov\export_shots_to_mov2.py
{'project': u'hakkebakke', 'overwrite_unchanged': False, 'steps': ['denoise'], 'output_dir': '', 'shots': [u'q001.0_s024.0', u'q001.0_s025.0', u'q001.0_s028.0', u'q001.0_s031.0', u'q001.0_s033.0', u'q003.0_s001.0', u'q004.0_s009.0', u'q006.0_s001.0', u'q006.0_s002.0', u'q006.0_s004.0', u'q006.0_s006.0', u'q006.0_s007.0', u'q006.0_s008.0', u'q006.0_s011.0', u'q006.0_s013.0', u'q006.0_s015.0', u'q006.0_s016.0', u'q006.0_s018.0', u'q006.0_s019.0', u'q006.0_s020.0', u'q006.0_s022.0', u'q006.0_s023.0', u'q006.0_s028.0', u'q006.0_s030.0', u'q007.0_s002.0', u'q007.0_s003.0', u'q007.0_s004.0', u'q007.0_s005.5', u'q007.0_s007.0', u'q007.0_s008.0', u'q007.0_s009.0', u'q007.0_s011.0', u'q007.0_s012.0', u'q007.0_s013.0', u'q007.0_s016.0', u'q007.0_s019.0', u'q007.0_s020.0', u'q008.0_s001.0', u'q008.0_s002.0', u'q008.0_s004.0', u'q008.0_s009.0', u'q008.0_s021.0', u'q008.3_s022.0', u'q008.3_s024.0', u'q008.3_s025.0', u'q008.3_s026.0', u'q008.3_s028.0', u'q008.3_s029.0', u'q008.3_s031.0', u'q008.3_s037.0', u'q008.7_s046.0', u'q008.7_s057.0', u'q008.7_s063.0', u'q009.0_s005.0', u'q009.0_s009.0', u'q009.0_s011.0', u'q009.0_s024.7', u'q009.3_s025.0', u'q009.3_s029.0', u'q009.3_s032.0', u'q009.3_s035.0', u'q009.3_s036.0', u'q009.3_s038.0', u'q009.3_s039.5', u'q009.3_s042.0', u'q009.3_s044.0', u'q009.3_s045.0', u'q009.5_s056.0', u'q009.5_s061.5', u'q009.7_s067.0', u'q009.7_s070.0', u'q011.7_s054.0', u'q012.0_s010.0', u'q012.0_s016.0', u'q012.0_s022.0', u'q012.5_s036.5', u'q012.5_s043.0', u'q013.0_s013.0', u'q013.0_s016.5', u'q013.0_s024.0', u'q013.0_s028.0', u'q014.0_s013.0', u'q015.0_s002.0', u'q015.0_s007.0', u'q017.0_s001.0', u'q017.0_s005.0', u'q017.0_s007.0', u'q017.0_s009.0', u'q017.0_s011.0', u'q017.0_s013.0', u'q017.0_s015.5', u'q018.0_s026.0', u'q018.0_s044.0', u'q018.0_s045.3', u'q018.0_s047.0', u'q019.0_s004.0', u'q019.0_s005.0', u'q019.0_s007.0', u'q019.0_s009.0', u'q019.0_s011.0', u'q019.0_s013.0', u'q019.0_s017.1', u'q019.0_s017.2', u'q019.0_s017.6', u'q019.0_s018.0', u'q019.0_s019.0', u'q019.0_s021.0', u'q019.0_s022.0', u'q019.0_s031.0', u'q019.0_s032.0', u'q019.0_s037.0', u'q020.0_s004.0', u'q020.0_s005.0', u'q021.0_s004.0', u'q021.0_s007.0', u'q021.0_s008.0', u'q021.0_s040.0', u'q021.0_s043.0', u'q021.0_s047.0', u'q021.0_s049.0', u'q021.0_s050.0', u'q200.0_s006.0', u'q200.0_s006.5', u'q200.0_s007.0', u'q200.0_s007.5', u'q200.0_s008.0', u'q200.0_s008.5', u'q200.0_s008.7', u'q200.0_s009.0', u'q200.0_s009.5', u'q300.0_s001.0', u'q300.0_s002.0', u'q300.0_s003.0', u'q300.0_s004.0', u'q300.0_s005.0'], 'seqs': None, 'update_changed': True, 'create_new': True}

"{'project': u'knerten4', 'overwrite_unchanged': False, 'steps': ['shoot','block','anim','cache_anim',], 'output_dir': '', 'shots': [u'q001.0_s001.0', u'q001.0_s002.0', u'q001.0_s005.0', u'q002.0_s020.0', u'q004.0_s056.0', u'q005.0_s074.0', u'q005.0_s076.0', u'q005.0_s077.0', u'q005.0_s078.0', u'q006.0_s105.0', u'q007.0_s137.0', u'q007.0_s138.0', u'q008.0_s155.0', u'q008.0_s159.0', u'q008.0_s162.0', u'q008.0_s164.0', u'q009.0_s194.0', u'q009.0_s196.0', u'q010.0_s205.0', u'q010.0_s268.0', u'q010.0_s269.0', u'q012.0_s312.0', u'q012.0_s313.0', u'q012.0_s315.0', u'q014.0_s331.0', u'q014.0_s332.0', u'q014.0_s333.0', u'q015.0_s354.0', u'q015.0_s355.0', u'q016.0_s380.0', u'q016.0_s383.0', u'q016.0_s394.0', u'q016.0_s395.0', u'q016.0_s396.0', u'q017.0_s413.0', u'q017.0_s415.0', u'q018.0_s420.0', u'q018.0_s421.0', u'q018.0_s426.0', u'q018.0_s428.0', u'q018.0_s430.0', u'q018.0_s431.0', u'q018.0_s432.0', u'q018.0_s434.0', u'q018.0_s436.0', u'q018.0_s437.0', u'q018.0_s438.0', u'q018.0_s440.0', u'q018.0_s443.0', u'q018.0_s444.0', u'q018.0_s445.0', u'q018.0_s446.0', u'q018.0_s448.0', u'q018.0_s449.0', u'q018.0_s451.0', u'q018.0_s453.0', u'q018.0_s455.0', u'q018.0_s457.0', u'q020.0_s511.0', u'q020.0_s513.0', u'q020.0_s517.0', u'q020.0_s523.0', u'q021.0_s544.0', u'q021.0_s546.0', u'q021.0_s548.0', u'q021.0_s549.0', u'q021.0_s550.0', u'q021.0_s552.0', u'q021.0_s554.0', u'q021.0_s555.0', u'q021.0_s556.0', u'q021.0_s557.0', u'q021.0_s559.0', u'q021.0_s563.0', u'q021.0_s565.0', u'q021.0_s568.0', u'q021.0_s570.0', u'q021.0_s572.0', u'q021.0_s573.0', u'q021.0_s574.0', u'q022.0_s577.0', u'q022.0_s582.0', u'q022.0_s584.0', u'q022.0_s586.0', u'q022.0_s611.0', u'q022.0_s612.0', u'q022.0_s613.0', u'q022.0_s614.0', u'q023.0_s615.0', u'q023.0_s617.0', u'q023.0_s619.0', u'q023.0_s621.0', u'q023.0_s622.0', u'q023.0_s624.0', u'q023.0_s625.0', u'q023.0_s626.0', u'q024.0_s638.0', u'q024.0_s640.0', u'q024.0_s642.0', u'q025.0_s653.0', u'q025.0_s655.0', u'q027.0_s691.0', u'q027.0_s693.0', u'q027.0_s695.0', u'q027.0_s702.0', u'q027.0_s704.0', u'q027.0_s706.0', u'q027.0_s709.0', u'q028.0_s711.0', u'q028.0_s713.0', u'q028.0_s716.0', u'q028.0_s734.0', u'q030.0_s756.0', u'q030.0_s758.0', u'q033.0_s872.0', u'q033.0_s892.0', u'q033.0_s895.0', u'q033.0_s911.0', u'q035.0_s959.0', u'q037.0_s986.0', u'q037.0_s987.0', u'q037.0_s988.0', u'q037.0_s989.0', u'q037.0_s990.0', u'q037.0_s991.0', u'q039.0_s1010.0', u'q039.0_s1012.0', u'q039.0_s1028.0'], 'seqs': None, 'update_changed': True, 'create_new': True}"


"""