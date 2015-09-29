import time
import datetime as dt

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


import qshot
import qshot.api
qshot.api.RETURN_TYPE = 2
import qshot.apps.export_shots_to_mov.submit as submit
import qshot.api.entitylist as _entitylist
#from qshot.api.find import find
import qshot.api.find as api_find
import qshot.api.movie as api_movie
import qshot.api.db as api_db
import qshot.sql.model as m

import qshot.apps.export_movie.output_paths as outpaths
import qshot.programs.rv.session as rvsession
import qshot.programs.rv.rv as rv
from qshot import Path

DECLARATIVE = True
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



def get_shots(projectname, step, seqnames=None, shotnames=None):
	"""Returns list of shots for given project, with 'latest_version' on each
	shot set to the newest version or the given step. If requesting multiple
	steps, returns multiple entries for the same shot - one for each step"""
	#from qshot.api.entitylist import VersionList
	tm = time.time()
	if seqnames and shotnames:
		raise qshot.ArgumentError('seqnames and shotnames cant be used simultaneously')
	if isinstance(seqnames, basestring):
		seqnames = [seqnames]
	if isinstance(shotnames, basestring):
		shotnames = [shotnames]

	args = {
	    'projectname': projectname,
	    #step = ['layout','anim','block','render'],
	    'step': step,
	    'master': True}
##	if seqnames:
##		#shotnames = api_db.execute(("SELECT code FROM Shot WHERE projectname='%s' "
##		#                            "AND seqname IN ('%s') AND retired=0")\
##		#                           % (projectname, "','".join(seqnames)))
##		#shotnames = [x['code'] for x in shotnames]
##		#args['magic'] = ['code','contains',seqname+'*']
##
	if seqnames:
		args['magic'] = ['code','contains', [s+'%' for s in seqnames]]
	elif shotnames:
		args['magic'] = ['code','contains', [s+'%' for s in shotnames]]

	versions = api_find.find('Version', **args)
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
	if shotnames: # If shotnames passe, filter out those that doent match. This is INCREDIBLY inefficient of course, but Im on a deadline here, so shut up
		shots = [s for s in shots if s.code in shotnames]
	return shots

def export_quicktime(entity_type,
                     entities,
                     create_new = True,
                     update_existing = True,
                     update_same = False,
                     batch = None,
                     qube = True,
                     error_callback = None,
                     playback_settings = _OPTIONS, ):
	if batch is None:
		batch = len(entities)>1
	kwargs = locals().copy()
	kwargs.pop('entities')
	if not entities:
		print 'ERROR: No shots specified'
		return {'new': [], 'update': [], 'same': []}

	del(entity_type, create_new, update_existing, update_same, batch, qube,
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
		_get_rvio_command(entity, NEW, SAME, UPDATE, ACTIVITY,
		                  kwargs['playback_settings'], prpaths)


	# do submit to qube
	did_what = []
	projectname = entities[0].projectname
	project_id = entities[0].project_id

	if not kwargs['qube']:
		movs = []
		if NEW and kwargs['create_new']:
			movs.extend(NEW)
		if UPDATE and kwargs['update_existing']:
			movs.extend(UPDATE)
		if SAME and kwargs['update_same']:
			movs.extend(UPDATE)
		do_submit('batch', projectname, project_id, movs)
	else:
		if NEW and kwargs['create_new']:
			do_submit('create', projectname, project_id, NEW,
				      kwargs['batch'], kwargs['qube'])
			for x in NEW:
				did_what.append('NEW '+x['movie'])

		if UPDATE and kwargs['update_existing']:
			do_submit('update', projectname, project_id, UPDATE,
				      kwargs['batch'], kwargs['qube'])
			for x in UPDATE:
				did_what.append('UPDATE '+x['movie'])

		if SAME and kwargs['update_same']:
			do_submit('overwrite', projectname, project_id, SAME,
				      kwargs['batch'], kwargs['qube'])
			for x in SAME:
				did_what.append('OVERWRITE '+x['movie'])

	m.Activity.commit()
	print '\n'.join(did_what)

	return {'new': NEW, 'update': UPDATE, 'same': SAME}


def _get_rvio_command(entity, NEW, SAME, UPDATE, ACTIVITY, playback_settings, prpaths):
	version = entity['version_latest']
# oh but whyyyyyyyy
##	if 'v000' in version['code']:
##		print 'Skip',version['code']
##		return

	if entity['projectname'] == 'solan2' and 'q200.0' in entity['code']:
		return
	if 'q666' in entity['code']:
		return
	if 'for_teaser_only' in version['code']:
		return

	force_size_hack = None
	if entity['projectname'] == 'solan2':
		# what if its denoise, oh my
		force_size_hack = (1280,0)
##		elif entity['projectname'] == 'knutsen':
##			force_size_hack = (1440,0)
	options, playlist = rv.get_playlist_from_shotlist(None, [entity],
	                                                  PAGE_TYPE='Shot',
	                                                  OPTIONS=playback_settings)
	session = rv.Rv(playlist,
		             #rvpush = True,
		             rvpush_operation = 'set',
		             rvpush_tag = str(int(time.time())),
		             outfps = 24,
	                 force_size_hack = force_size_hack,
		             **options)
##		session.play()

	#session.playlist.RVIO_HACK_2014 = True

	outpath = prpaths.get('movie_shot', seqname=entity['seqname'],
		                  shotname=entity['code'], step=version['step'])
	#outpath = outpath.parent / version['code'] + '.mov'

	if version['projectname'] == 'solan2' and version['step'] == 'comp':
		outpath = outpath.parent / entity['code'] + '_comp.mov'

##	if version['projectname'] == 'hakkebakke' and 'animatic.mov' in outpath:
##		outpath = outpath.replace('animatic.mov', 'animatic1.mov')

	# TEST TEST TEST
	#outpath = outpath.replace('sequences','new_comp_2015-04-09')
	cmd = session.get_command(outpath, max_width=1280, max_height=720)

	entry = {'version_code': version['code'],
	         'version_id': version['id'],
	         'shot_code': entity['code'],
	         'shot_id': entity['id'],
	         'movie': outpath,
	         'movie_date': None,
	         #'qube_id': None,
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

	text = '\n'.join([e['movie'] for e in entries])
	text += '\n\n' + '\n\n'.join(TEXT)
	print text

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

	if batch or not qube:
		# SUBMIT BATCH JOB -----------------------------------------------------
		entries, batchfile, job = submit.submit_batch_command(what, projectname, qube, BATCH_COMMANDS)
##		activity.description += ' (Qube id: %i)' % job['id']
##	activity.add_to_session()
##	activity.commit()


def export_shot(project, steps, seqs=None, shots=None,
                create_new=True, update_existing=True, update_same=True,
                qube=QUBE):
	if isinstance(shots, basestring):
		shots = [shots]
##	if not seq:
##		seqs = list(set([s[:13] for s in shotnames]))

	shotrecords = get_shots(project, steps, seqs, shots)
	return export_quicktime('Shot', shotrecords,
	                        create_new, update_existing, update_same,
	                        batch=None, qube = qube)







if __name__=='__main__':
	if 1:
		# edit these arguments to run manually
		PROJECT = 'odd'
		STEPS = ['layout']
		SEQNAMES = []
		SHOTNAMES = []
		result = export_shot(PROJECT, STEPS, SEQNAMES, SHOTNAMES)
	else:
		# command line use
		if len(sys.argv) == 6:
			project, steps, seqs, shots, show_feedback = sys.argv[1:]
		else:
			project, steps, seqs, shots = sys.argv[1:]
			show_feedback = False

		steps = [x.strip() for x in steps.split(',')]
		if seqs=='x':
			seqs = []
		else:
			seqs  = [x.strip() for x in seqs.split(',')]
		if shots=='x':
			shots = []
		else:
			shots = [x.strip() for x in shots.split(',')]

		result = export_shot(project, steps, seqs, shots)
		if show_feedback:
			print'\n'
			print '-'*80
			print 'Created %i movies' % len(result['new'])
			print 'Updated %i movies' % len(result['update'])
			print 'Resubmitted %i movies' % len(result['same'])
			raw_input('\nDone. Press Enter to quit.')
##	except Exception as err:
##		from qshot.lib.error_handling import stacktrace
##		trace = stacktrace(err)
##		print '\n'.join(trace)
##		print 'sys.argv:' + '\n'.join(trace)
##
##		print repr(err)
##		print 'That didnt work. Please maximize this window and send a screengrab of it to Jo'
##		raw_input('')