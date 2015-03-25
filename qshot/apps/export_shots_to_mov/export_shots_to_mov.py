import time
import qshot
import qshot.apps.export_shots_to_mov.submit as submit
import qshot.api.entitylist as _entitylist
#from qshot.api.find import find
import qshot.api.find as api_find
import qshot.api.movie as api_movie
import qshot.api.db as api_db
import qshot.sql.model as m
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

		force_size_hack = None
		if entity['projectname'] == 'solan2':
			force_size_hack = (1280,0)
		#elif entity['projectname'] == 'knutsen':
		#	force_size_hack = (1440,0)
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
		#session.play()

		session.playlist.RVIO_HACK_2014 = True

		#import qshot.projectpaths.projectpaths as prp
		outpath = prpaths.get('movie_shot', seqname=entity['seqname'],
			                  shotname=entity['code'], step=version['step'])
		outpath = outpath.parent / version['code'] + '.mov'
		# dear lord
		if version['projectname'] == 'solan2' and version['step'] == 'comp':
			outpath = outpath.parent / entity['code'] + '_comp.mov'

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
				# DO THE SUBMIT TO QUBE!
				job = submit.submit_rvio_to_qube(projectname, entry['command'])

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
	PROJECT = 'knutsen'
	STEP = 'comp' # single step, or ['layout','anim','block','render']
	if PROJECT=='solan2':
		api_movie._sync_movies_versions('solan2', 'shoot')
	update_movies(PROJECT, STEP)
