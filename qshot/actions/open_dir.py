from qshot import api
import qshot.commands as _qshot_commands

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

	# this is from some 2.7 merge, I think. Need to test it
	##elif (entity_type == 'Asset'
	##      or entity_type=='Task' and entities[0]['link_type']=='Asset'): # @open_dir_2018
	##	import qshot.entities.asset.asset_actions as asset_actions
	##	asset_actions.open_asset_folders(entities, self.window,
	##	                                 selected_task_step=args.get('selected_task_step'))
	##	return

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