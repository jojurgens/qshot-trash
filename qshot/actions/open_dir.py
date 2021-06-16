# The open/create files & folders functionality is a total mess that has
# been written over a period of 4 or 5 years. We're moving all the code
# into a couple of modules, then we'll clean it all up in time for Qshot 4

import os
from qshot import api, Path, RAISE_HELL, _entity_hash
import bloody_mess
import qshot.projectpaths.assetpath2 as ap2


def open_dir(app, window, page, entities, selected_task_step=''): # app/gui dependent
	import qshot

	entity_type = api.get_entity_type(entities)
	paths = []

	if entity_type in ('Shot', 'Version','Cut'):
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
		missing = []

		def callback(missing, entity_type, entity, projectpaths, path, result):
			if not result:
				missing.append(path)

		for e in entities: # Version page only?
			open_dir_command(entity_type, e,
			                 callback = lambda *x: callback(missing, *x))
		if missing:
			if len(missing)==1:
				app.show_warning('Could not find folder\n' + missing[0])
			else:
				app.show_warning('Could not find folders\n' + '\n'.join(missing))
		return

	if entity_type == 'Sequence':
		for e in entities:
			paths.append('%s/footage/%s' % (e['project']['path_root'],
		                                    e['code']))

	elif entity_type == 'Take':
		if entities[0]['project']['technique'] == 'Stop Motion':
			if entities[0]['project']['code']==qshot.KARDEMOMMEBY:
				import qshot.sm.slatepaths
				for take in entities:
					pth = qshot.sm.slatepaths._get_paths_from_take(take)
					paths.append(pth['take_dir'])
			else:
				import qshot.sm.takepaths as dragon_paths
				for e in entities:
					takedata = qshot.core.compatibility.entity_dict(e)
					takedir = dragon_paths.get_paths(**takedata)['take_dir']
					paths.append(takedir)
		else:
			import qshot.projectpaths.version_path as version_path
			for e in entities:
				version = e.get('version_latest')
				if version not in (None, '', 'deferred_load'):
					paths.append(version_path.get_path(version).parent)


	elif (entity_type == 'Asset'
          or entity_type=='Task' and entities[0]['link_type']=='Asset'):
		open_asset_folders(app, entities, selected_task_step)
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


def open_dir_command(entity_type, entity, projectpaths=None, callback=None, widget=None):
	# called by open_dir - God what a mess
	filepath, dirpath = '', ''
	if entity_type == 'Shot':
		#RAISE_HELL('open_dir_command > Shot')
		from qshot.commands import get_shotdir
		dirpath = get_shotdir(entity, projectpaths)

	if entity_type == 'Version':
		#RAISE_HELL('open_dir_command>Version')
		# 33893s - merge with C:\qvisten_pipeline\qshit-dev\qshot\entities\shot\page\shot_actions.py
		import qshot.projectpaths.version_path as vpath
		filepath = vpath.get_path(entity)
		if not filepath:
			# Try again with movie instead
			filepath = vpath.get_path(entity, movie=True)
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

def open_asset_folders(app, entities, selected_task_step): # @open_dir_2018
	from qshot.qt import QtGui, Qt, QtCore
	#paths = bloody_mess.get_asset_paths(entities, selected_task_step)
	paths = [ap2.assetpath_from_entity(e, selected_task_step) for e in entities]

	if len(paths)>10 and widget is not None:
		reply = Question(widget, 'That\'s a lot',
		                 'Are you sure you want to open %i folders?' % len(paths),
		                 Yes | No, Yes)
		if reply == No:
			return

	missing = []
	exists = []
	for pth in paths:
		pth = Path(pth)
		if not pth.exists():
			missing.append(pth)
		else:
			exists.append(pth)

	for pth in sorted(set(exists)):
		pth.startfile()

	if missing:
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
				f.startfile()

from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
class OpenVersionFoldersAction(QtGui.QAction):
	# Experiment with using actual Qt QActions directly
	def __init__(self, parent, versions, maxFolders=10, icon=None, movie=None):
		QtGui.QAction.__init__(self, parent)
		self._versions = versions
		self._movie = movie
		self.setIcon(qicons.folders.folder_imseq.QIcon)
		self.setText('Open Current Version Folder%s' % ('s' if len(versions) > 1 else ''))
		# self.setShortcut('Ctrl+Alt+V') Much thrickier than you'd think!

		if (versions in ('deferred_load', [], None)
			and (isinstance(versions, list) and versions[0]=='deferred_load')):
			self.setEnabled(False)

		self.triggered.connect(self.execute)
		self._paths = None

	def execute(self, dryRun=False):
		if not self._paths:
			self._paths = _get_version_paths(self._versions)
			for p in self._paths:
				p.startfile()
	##if len(versions)>10 and parent:
	##	parent.appCommand.emit(C.signal_showAppMessage,
	##	                       {'level': 'warn',
	##	                        'message': 'Can\'t open more than 10 folders at a time'})
	##missing = []
	##if missing:
	##	if parent:
	##		QtGui.QMessageBox.warning(parent, 'Not found', 'Could not find\n' + '\n'.join(missing))
	##		raise OSError('Could not find' + ', '.join(missing))


def _get_version_paths(versions, check_exists=False):
	if not versions:
		return []
	import qshot.projectpaths.version_path as vpath

	paths = []
	for v in versions:
		filepath = vpath.extract_path(v)
		if check_exists and not filepath.exists():
			continue
		paths.append(filepath)
	parentdirs = list(set([p.parent for p in paths]))
	return parentdirs