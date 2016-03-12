import os, sys
import _qshot_core
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.commands as qshot_commands
from qshot import Path

class Application(_qshot_core.Application):
	__id__ = ('qScripts','qShot_%s%s' \
	           % (qshot.__version__, ('', '_maya')['maya' in sys.executable]))
	name = 'QshotWindow'
	THINGS = {}
	PAGES = {}
	SUBPAGES = {}

	_beta = {
	    'use_view_under_mouse': False
	}

	def __init__(self, projectname='', parent_widget=None):
		self.app_id = self.__id__
		self.id = self.__id__
		super(Application, self).__init__(projectname=projectname,
		                          parent_widget=parent_widget)

		# WingIDE helpers
		import qshot.gui.main
		isinstance(self.window, qshot.gui.main.QshotWindow)

##	def execute_command(self, operation, args):
##		# the 'execute' prefix ar just there to make searching easier - will be removed
##		if operation == 'execute_open_dir':
##			result = self.open_dir(args)
##		elif operation == 'execute_thumbnail_command':
##			result = self.thumbnail_command(**args)
##		return result


##		elif what in ('export_selected_mov', 'export_all_mov'):
##			reload(shot_actions)


	def _command_open_dir(self, entity_type, entity, projectpaths=None, callback=None):
		qshot_commands.open_dir(entity_type, entity, projectpaths, callback)

##	def export_movie(self, entities):
##		import qshot.apps.export_shots_to_mov.export_shots_to_mov_gui as gui
##		reload(gui)
##		window = gui.Window(self.window, shots=entities)
##		window.show()
##		self.THINGS.setdefault('ExportMovieWindow', [])
##		# use weakref here
##		self.THINGS['ExportMovieWindow'].append(window)
##		return window

	def _show_shabang_kaboohm(self, operation, args):
		entities = args['entities']
		import qshot.apps.footage.scan_footage as scan_footage
		reload(scan_footage)

		project = {'id':entities[0]['project']['id'],
		                  'code':entities[0]['project']['code'],
		                  'path_root':entities[0]['project']['path_root']}
		entities = [{'id':x['id'],
		                 'code':x['code']} for x in entities]

		app = scan_footage.BatchGuiApp(self, self.window, project,
		                               what = operation,
		                               shots = entities)
		app.show()

		#self.THINGS.setdefault(name, [])
		#self.APPS.setdefault(name, [])
		# use weakref here?
		# some kind of handling when closing?
		self.THINGS['BatchGuiApp'].append(app.window)
		self.APPS['BatchGuiApp'].append(app)
		return app

	def export_movies(self, args):
		return self._show_shabang_kaboohm('export_movie_dialog', args)

	def scan_versions(self, args):
		return self._show_shabang_kaboohm('export_versions_dialog', args)
##		entities = args['entities']
##		import qshot.apps.footage.scan_footage as scan_footage
##		reload(scan_footage)
##		_project_debug = {'id':entities[0]['project']['id'],
##		                  'code':entities[0]['project']['code'],
##		                  'path_root':entities[0]['project']['path_root']}
##		_shots_debug = [{'id':x['id'],
##		                 'code':x['code']} for x in entities]
##		# 'project':_project_debug}
##		app = scan_footage.Application(self.window, _project_debug,
##		                               what='export_movies',
##		                               shots=_shots_debug)
##		app.show()
##		app.window.show()
##
##		self.THINGS.setdefault('ExportMovieWindow', [])
##		self.APPS.setdefault('ExportMovieWindow', [])
##		# use weakref here
##		self.THINGS['ExportMovieWindow'].append(app.window)
##		self.APPS['ExportMovieWindow'].append(app)
##		return app

		"""
		args = {'python': qshot.PYTHON,
	            'root': qshot.ROOT,
	            'projectname': entities[0]['projectname'],
	            'steps': steps,
	            'shotnames': ','.join([e['code'] for e in entities])}
		if args['projectname'] == 'odd':
			args['steps'] += ',color2d'
		if args['projectname'] in ('solan2','hakkebakke'):
			args['steps'] = 'comp'

		if debug:
			import qshot.entities.version.scan_folders_command_4 as scan
			scan.go_baby([entities[0]['projectname']],
			             steps.split(','),
			             [e['code'] for e in entities])
		else:
			command = ('{python} {root}/entities/version/scan_folders_command_4.py '
				      ' {projectname} {steps} {shotnames}').format(**args)

			if args['projectname']  in ('solan2','hakkebakke'):
				command += ('\n{python} {root}/sm/footage/scan_footage.py '
					       'denoise {projectname} {shotnames} x x').format(**args)
				command += ('\n{python} {root}/sm/footage/scan_footage.py '
					       'cleanup {projectname} {shotnames} x x').format(**args)

			bat = Path().tempfile(suffix='.bat').write(command)
			print command
			bat.startfile()
			if os.getenv('USERNAME',os.getenv('USER')) in ('jo','joju'):
				clipboard = QtGui.QApplication.clipboard()
				clipboard.setText(command)

##		if project == 'solan2':
##			shots = [row.sourcedata for row in rows]
##			#from qshot.api.find import fancyfind
##			shot_ids = [s['id'] for s in shots]
##			#shot_records = fancyfind('Shot', id=shot_ids, joinedload=['takes'])
##			from qshot.sql.model import Shot
##			shot_records = Shot.find(Shot.id.in_(shot_ids), joinedload=['takes'])
##			pyfile = qshot.ROOT + r"/programs/dragon/scan_scene.py"
##			import qshot.programs.dragon.scan_scene as scan
##			command = []
##			for shot in shot_records:
##				for take in shot.takes:
##					print 'SCAN', take
##					scan.scan_denoisedir(take)
##
##				#  solan2 q002.0_s009.0_anim1_t1 denoise d99739b0-690f-11e4-a720-005056c00008
##				#command.append(qshot.PYTHON + ' "'+pyfile+'" %s %s %s' % (project, steps, ','.join(shotnames))



	def open_dir(self, entities):
		#self.__log.debug(u"EntityPage.cmd_open_dir(paths='%s')" % paths)
		page = self.window.currentPage()
		entity_type = self.get_entity_type(entities)

		if entity_type in ('Shot', 'Version'):
			if entity_type == 'Shot' \
			   and page.project['technique'] == 'Stop Motion':
				import qshot.entities.take.page.take_actions as take_actions
				take_actions.open_shot_folder(page.widget, page.get_selected_entities())
				return
			missing = []

			def callback(missing, entity_type, entity, projectpaths, path, result):
				if not result:
					missing.append(path)

			for e in entities:
				self._command_open_dir(entity_type, e,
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
			import qshot.programs.dragon.paths as dragon_paths
			paths = []
			for e in entities:
				takedata = qshot.compatibility.entity_dict(e)
				takedir = dragon_paths.get_paths(**takedata)['take_dir']
				paths.append(takedir)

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


	def thumbnail_command(self, operation, entities):
		#self.__log.debug(u"EntityPage.cmd_thumbnail_command(operation='%s')" % operation)
		import qshot.thumbnail_party
		"""
		if operation == 'refresh_filmstrip_only':
			entities = page.get_selected_entities()
			import qshot.thumbnail.thumbnail_25 as thumbnail_25
			thumbnail_25.refresh_thumbnails(page.page_type, entities,
			                                refresh_thumbnail=False, refresh_filmstrip=True)
			page.reloadGrid('refresh_filmstrip_only')
		"""
		entity_type = self.get_entity_type(entities)

		if operation in ('height', 'width', 'longest'):
			qshot.thumbnail_party.refresh_thumbnails(entity_type, entities, operation)

		elif operation in ('clear', 'clear_thumbnail'):
			qshot.thumbnail_party.clear_thumbnails(entities)

		elif operation=='clear_filmstrip':
			qshot.thumbnail_party.clear_filmstrips(entities)

		elif operation=='refresh':
			qshot.thumbnail_party.refresh_thumbnails(entity_type, entities)


	def get_entity_type(self, entities):
		if not entities:
			raise qshot.ArgumentError('No entities specified')
		typ = [e['entity_type'] for e in entities]
		if len(set(typ)) > 1:
			raise qshot.ArgumentError('More than one entity type in list')
		return typ[0]

	# debug things
	def _shell_globals(self, print_=False):
		glob = {}#globals().copy()
		glob['app']  = self
		glob['qs']   = self.window
		glob['qshot']   = qshot
		glob['page'] = lambda: self.window.current_page()
		glob['grid'] = lambda: self.window.current_page().GRID
		glob['controller'] = lambda: self.window.current_page().GRID.CONTROLLER
		glob['view'] = lambda: self.window.current_page().GRID.CONTROLLER.VIEW
		glob['subtabs'] = lambda: self.window.current_page().subtabs
		glob['noteWidget'] = lambda: self.window.current_page().note_edit

##		#glob['page'] = glob['qs'].current_page()
##		#glob['data'] = glob['page'].ENTITY_LIST2 if hasattr(glob['page'], 'ENTITY_LIST2') else None
##		glob['grid'] = glob['page'].GRID if hasattr(glob['page'], 'GRID') else None
##		if glob['grid']:
##			glob['controller'] = glob['page'].GRID.CONTROLLER
##			glob['view'] = glob['page'].GRID.CONTROLLER.VIEW
##			glob['viewManager'] = glob['page'].GRID.CONTROLLER.viewManager
##		else:
##			for k in ('controller', 'view', 'viewManager'):
##				glob[k] = None
##		glob['subtabs'] = glob['page'].__dict__.get('subtabs')
##		glob['noteWidget'] = glob['page'].__dict__.get('note_edit')
##		glob['noteWidget'] = glob['page'].__dict__.get('note_edit')
		glob['refreshGlobals'] = self._shell_globals
		if print_:
			print ("""Welcome to the Qshot Shell.
A couple of globals - press the Refresh Global to update:
app
engine
qs          qshot window
qs          qshot package
page()      currently loaded page
data()        afffafa
subtabs()     {subtabs}
noteWidget()  noteWidget
controller()  controller
view()        view
viewManager() viewManager
""").format(**glob)
		return glob


