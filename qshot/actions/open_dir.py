import os
from qshot import api, Path
import qshot.commands as _qshot_commands
import bloody_mess

def open_dir(app, window, page, entities, self):

	entity_type = api.get_entity_type(entities)

	if entity_type in ('Shot', 'Version','Cut'):
		if entity_type == 'Shot' \
	       and entities[0]['project']['technique'] == 'Stop Motion':
			import qshot.entities.take.page.take_actions as take_actions
			take_actions.open_shot_folder(page.widget, page.get_selected_entities())
			return
		elif entity_type == 'Cut': # CutPage hack 38292
			import qshot.entities.take.page.take_actions as take_actions
			entities = [x['shot'] for x in page.get_selected_entities()]
			take_actions.open_shot_folder(self.window, entities)
			return
		missing = []

		def callback(missing, entity_type, entity, projectpaths, path, result):
			if not result:
				missing.append(path)

		for e in entities:
			_qshot_commands.open_dir(entity_type, e,
			                          callback = lambda *x: callback(missing, *x))
		if missing:
			if len(missing)==1:
				self.show_warning('Could not find folder\n' + missing[0])
			else:
				self.show_warning('Could not find folders\n' + '\n'.join(missing))
		return

	if entity_type == 'Sequence':
		paths = []
		for e in entities:
			paths.append('%s/footage/%s' % (e['project']['path_root'],
		                                    e['code']))

	elif entity_type == 'Take':
		import qshot
		import qshot.programs.dragon.paths as dragon_paths
		paths = []
		for e in entities:
			takedata = qshot.core.compatibility.entity_dict(e)
			takedir = dragon_paths.get_paths(**takedata)['take_dir']
			paths.append(takedir)

	elif (entity_type == 'Asset'
          or entity_type=='Task' and entities[0]['link_type']=='Asset'):
		import qshot.actions.open_dir as open_dir
		open_dir.open_asset_folders(entities, self.window,
	                                selected_task_step=kwargs.get('selected_task_step'))
		return

	else:
		paths = [e['path_root'] for e in entities]
		paths = [p for p in paths if p]

	if not paths:
		self.show_error('The root folder has not been set for any of the selected items')
		return

	missing = []
	for path in paths:
		if os.path.exists(path):
			if path.startswith('//'):
				path = path.replace('/','\\')
			os.startfile(path)
		else:
			missing.append(path)

	if missing:
		self.show_error('Could not find\n.%s' % '\n'.join(missing))

def open_asset_folders(entities, widget=None, selected_task_step=None): # @open_dir_2018
	from qshot.qt import QtGui, Qt, QtCore
	paths = bloody_mess.get_asset_paths(entities, selected_task_step)

	if len(paths)>10 and widget is not None:
		reply = Question(widget, 'That\'s a lot',
		                 'Are you sure you want to open %i folders?' % len(paths),
		                 Yes | No, Yes)
		if reply == No:
			return

	missing = []
	exists = []
	for asset, step, pth in paths.values():
		pth = Path(pth)
		if not pth.exists():
			missing.append((asset, step, pth))
		else:
			exists.append(pth)

	for pth in sorted(set(exists)):
		pth.startfile()

	if missing:
		message = {
		    'missing_str': '\n'.join([miss[2] for miss in missing]),
		    'message':     ('Some folders could not be found:'
		                    if exists else 'No folder found:'),
		    's':           ['','s'][len(missing)>1],
		    'it_them':     ['it','them'][len(missing)>1]}
		message_str = ('{message}:\n{missing_str}\n\n'
		               'Do you want to create {it_them} now?').format(**message)
		#if len(missing) == 1:
		reply = Question(widget, 'Error',  message_str, Yes | No, Yes)

		if reply==Yes:
			for f in missing:
				f[2].mkdir()
				f[2].startfile()