# The open/create files & folders functionality is a total mess that has
# been written over a period of 4 or 5 years. We're moving all the code
# into a couple of modules, then we'll clean it all up in time for Qshot 4

import os
from qshot import Path, RAISE_HELL, _entity_hash
from qshot import loggers
import qshot.core.support
from . import paths as fspaths

LOG = loggers.getLogger(__name__)


def open_dir(app, window, page, entities, selected_task_step=''): # app/gui dependent
	from qshot import api # avoid circular import

	LOG.debug('Open folders for %i %s' % (len(entities), entities[0]['entity_type'].lower()))
	import qshot
	from qshot import api

	entity_type = api.get_entity_type(entities)
	if entity_type=='Version':
		qshot.RAISE_HELL('This is just soooo deprecated')
		# this gets used by version page's toolbar opendir.it should use something else
		pass

	paths = []

	if entity_type in ('Shot', 'Version','Cut'):
		"""
		if entity_type == 'Shot' \
	       and entities[0]['project']['technique'] == 'Stop Motion' \
	       and entities[0]['project']['code'] in qshot.GRINIMOVIES:
			import qshot.entities.take.page.take_actions as take_actions
			take_actions.open_shot_folder(page.widget, page._pageSelectedEntities())
			return
		elif entity_type == 'Cut': # CutPage hack 38292
			import qshot.entities.take.page.take_actions as take_actions
			entities = [x['shot'] for x in page._pageSelectedEntities()]
			take_actions.open_shot_folder(window, entities)
			return
		"""
		missing = []

		def callback(missing, entity_type, entity, projectpaths, path, result):
			if not result:
				missing.append(path)

		for e in entities: # Version page only?
			_open_dir_command(entity_type, e,
							  callback = lambda *x: callback(missing, *x))
		if missing:
			if len(missing)==1:
				app.show_warning('Could not find folder\n' + missing[0])
			else:
				app.show_warning('Could not find folders\n' + '\n'.join(missing))
		return

	if entity_type == 'Sequence':
		from qshot.filesys.path_template import PathTemplate
		prp = PathTemplate(
			project=entities[0]['project'],
			projectdir=entities[0]['project']['path_root'],
		)
		for e in entities:
			paths.append(prp._ppget('seqdir', seqname=e['code']))

	elif entity_type == 'Take':
		if entities[0]['project']['technique'] == 'Stop Motion':
			if entities[0]['project']['code']==qshot.KARDEMOMMEBY:
				import qshot.apps.sm.slatepaths
				for take in entities:
					pth = qshot.apps.sm.slatepaths._get_paths_from_take(take)
					paths.append(pth['take_dir'])
			else:
				import qshot.apps.sm.takepaths as dragon_paths
				for e in entities:
					takedata = qshot.core.support.compatibility.entity_dict(e)
					takedir = dragon_paths.get_paths(**takedata)['take_dir']
					paths.append(takedir)
		else:
			import qshot.filesys.version_path as version_path
			for e in entities:
				version = e.get('version_latest')
				if version not in (None, '', 'deferred_load'):
					paths.append(version_path.get_path(version).parent)

	elif (entity_type == 'Asset'
          or entity_type=='Task' and entities[0]['link_type']=='Asset'):
		open_asset_folders(entities, selected_task_step, app)
		return

	#elif entity_type=='Task' and entities[0]['link_type']=='Asset':
	#	open_asset_folders(entities, widget=window, **args)

	else:
		paths = [e['path_root'] for e in entities]
		paths = [p for p in paths if p]

	if not paths: # Check Action state like in Shotgun?
		app.show_error('The root folder has not been set for any of the selected items')

	missing = []
	for path in paths:
		if os.path.exists(path):
			if path.startswith('//'):
				path = path.replace('/','\\')
			os.startfile(path)
		else:
			missing.append(path)

	if missing:
		app.show_error('Could not find\n.%s' % '\n'.join(missing))


def _open_dir_command(entity_type, entity, projectpaths=None, callback=None, widget=None):
	# called by open_dir - God what a mess
	filepath, dirpath = '', ''
	if entity_type == 'Shot':
		#RAISE_HELL('_open_dir_command > Shot')
		from .stuff import get_shotdir
		dirpath = get_shotdir(entity, projectpaths)

	if entity_type == 'Version':
		#RAISE_HELL('_open_dir_command>Version')
		# 33893s - merge with C:\qvisten_pipeline\qshit-dev\qshot\entities\shot\page\shot_actions.py
		from . import version_path
		filepath = version_path.get_path(entity)
		if not filepath:
			# Try again with movie instead
			filepath = version_path.get_path(entity, movie=True)
			if not filepath:
				raise Exception('Failed to get path for %s' % _entity_hash(entity))
		dirpath = filepath.parent

	if not dirpath.exists():
		if callback:
			# Why this cryptic callback system?
			return callback(entity_type, entity, projectpaths, dirpath, False)
		else:
			raise OSError(dirpath)

	if filepath and filepath.exists():
		filepath.selectfile()
	elif dirpath:
		dirpath.startfile()

	if callback:
		return callback(entity_type, entity, projectpaths, dirpath, True)
	return dirpath

def open_asset_folders(entities, step='', app=None): # @open_dir_2018
	paths = [fspaths.path_from_entity(e, step) for e in entities]

	missing = []
	exists = []
	for pth in paths:
		pth = Path(pth)
		if not pth.exists():
			missing.append(pth)
		else:
			exists.append(pth)

	open_folders_2023(exists, app, check_exists=False, check_is_folder=True)

	if missing and app:
		message = {
		    'missing_str': '\n'.join(missing),
		    'message':     ('Some folders missing'
		                    if exists else 'Folder missing'),
		    's':           ['','s'][len(missing)>1],
		    'it_them':     ['it','them'][len(missing)>1]}
		message_str = ('{message}:\n{missing_str}\n\n'
		               'Do you want to create {it_them} now?').format(**message)

		reply = app.gui.show_question(message_str, 'Missing Folders')

		if reply:
			for f in missing:
				f.mkdir()
			open_folders_2023(missing, app,
							  check_exists=False, check_is_folder=False)


def open_folders_2023(paths, app=None,
					  check_exists=True,
					  check_is_folder=True,
					  max_count=10):
	if len(paths) > max_count and app:
		reply = app.gui.show_question(
			'Are you sure you want to open %i folders?' % len(paths),
			'That\'s a lot')
		if not reply:
			return

	for pth in sorted(set(paths)):
		if (not check_exists or pth.exists()) \
			and (not check_is_folder or pth.isdir()):
			pth.startfile()