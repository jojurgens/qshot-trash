import os, sys, time

import _qshot_core
import qshot as _qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.commands as qshot_commands
from qshot import Path

class QshotApp(_qshot_core.Application):
	__id__ = ('qScripts','qShot_%s%s' \
	           % (_qshot.__version__, ('', '_maya')['maya' in sys.executable]))

	#name = 'Qshot'
	_app_id_2018 = 'QshotApp'

	_beta = {
	    'use_view_under_mouse': False
	}

	def __init__(self, app=None, widget=None, projectname='', errorlogger=''):
		self.app_id = self.__id__
		self.id = self.__id__
		self.qs3 = None
		super(QshotApp, self).__init__(app, widget, projectname, errorlogger)

		self.THINGS.update({'BatchGuiApp':[],
		                    'tagCombo': {},
		                    'tagListWidget': {}})
		self.APPS = {'BatchGuiApp':[]}
		self.api = ApiConnector(self)
		self.PAGES_COMPLETE = {}

		# WingIDE helpers
		import qshot.gui.main
		isinstance(self.window, qshot.gui.main.QshotWindow)

	#---------------------------------------------------------------------------
	# App guis
	#---------------------------------------------------------------------------
	def __apps(self):
		pass

	def _init_qshot3_app(self):
		if not any(['qshot3' in p for p in sys.path]):
			sys.path.append(r'C:\qvisten_pipeline\qshot3')
		import qshot3.gui.manage
		self.qs3 = qshot3.gui.manage.Qshot2Compat(self)


	def _show_shabang_kaboohm(self, operation, args):
		entities = args['entities']
		import qshot.apps.footage.scan_footage as scan_footage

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

	def show_loader(self, parent, showSplashScreen=True):
		os.system('blah blah blah')

	def scan_versions(self, args):
		return self._show_shabang_kaboohm('export_versions_dialog', args)

	def export_movies(self, args):
		return self._show_shabang_kaboohm('export_movie_dialog', args)

	def import_take(self, args):
		from qshot.sm.footage.import_take_gui import ImportTakeDialog
		gui = self.THINGS['import_take'] = ImportTakeDialog(self.window,
		                                                    args['target_take'])
		gui.resize(1000,700)
		gui.show()


	def scan_movies(self, project=None, entities=None, page=None, **xx):
		import qshot
		entities = entities or self.selectedEntities(page)
		project = project or entities[0]['project']
		cmd = (qshot.PYTHON + ' ' + _qshot.ROOT + '/api/movie.py ' \
		       + project['code'])

		bat = Path().tempfile(suffix='.bat').write(cmd)
		print bat
		if os.getenv('USERNAME',os.getenv('USER')) in ('jo','joju'):
			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(cmd)
		bat.startfile()


	def resubmit_comp_render(self, entities, batch, create_new_version): # FIXME 7663 crappy signal_command
		#entities = kwargs['entities']#.get('entities', self.selectedEntities(page))
		if not batch:
			self.show_warning('Gui render on farm not implemented')
			return
		import qshot.programs.nuke.resubmit_comp_render as resubmit
		resubmit.resubmit_comp_render(entities, batch, create_new_version, self)

	def submit_slapcomp_render(self, entities): # FIXME 7663 crappy signal_command
		if isinstance(entities, dict):
			entities = entities['entities'] # blarrgh
		import qshot.entities.shot.page.shot_actions as actions
		actions.submit_slapcomp(self.window, entities=entities)


	#---------------------------------------------------------------------------
	# COMMANDS
	#---------------------------------------------------------------------------
	def __commands(self): pass

	def open_dir(self, entities, page=None, **args):
		#self.__log.debug(u"EntityPage.cmd_open_dir(paths='%s')" % paths)
		page = page or self.window.currentPage()
		entity_type = self.get_entity_type(entities)

		if entity_type in ('Shot', 'Version','Cut'):
			if entity_type == 'Shot' \
			   and page.project['technique'] == 'Stop Motion':
				import qshot.entities.take.page.take_actions as take_actions
				take_actions.open_shot_folder(page.widget, page.get_selected_entities())
				return
			elif entity_type == 'Cut': # CutPage hack 38292
				import qshot.entities.take.page.take_actions as take_actions
				entities = [x['shot'] for x in page.get_selected_entities()]
				take_actions.open_shot_folder(page.widget, entities)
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
			import qshot
			import qshot.programs.dragon.paths as dragon_paths
			paths = []
			for e in entities:
				takedata = qshot.compatibility.entity_dict(e)
				drpath = dragon_paths.get_paths(**takedata)
				drpath = dragon_paths.local_machine_hack(drpath)
				paths.append(drpath['take_dir'])

		elif (entity_type == 'Asset'
		      or entity_type=='Task' and entities[0]['link_type']=='Asset'): # @open_dir_2018
			import qshot.entities.asset.asset_actions as asset_actions
			asset_actions.open_asset_folders(entities, self.window,
			                                 selected_task_step=args.get('selected_task_step'))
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

	def _command_open_dir(self, entity_type, entity, projectpaths=None, callback=None):
		qshot_commands.open_dir(entity_type, entity, projectpaths, callback)


	def thumbnail_command(self, operation, entities):
		#self.__log.debug(u"EntityPage.cmd_thumbnail_command(operation='%s')" % operation)
		import qshot.thumbnail_party
		entity_type = self.get_entity_type(entities)

		if operation in ('height', 'width', 'longest'):
			qshot.thumbnail_party.refresh_thumbnails(entity_type, entities, operation)

		elif operation=='crop':
			import qshot.qt.mediaviewer.cropimage as crop
			for e in entities:
				crop.cropThumbnail(self.window, e)

		elif operation in ('clear', 'clear_thumbnail'):
			qshot.thumbnail_party.clear_thumbnails(entities)

		elif operation=='clear_filmstrip':
			qshot.thumbnail_party.clear_filmstrips(entities)

		elif operation=='refresh':
			qshot.thumbnail_party.refresh_thumbnails(entity_type, entities)


	#---------------------------------------------------------------------------
	# API
	#---------------------------------------------------------------------------
	def __api(self): pass

	@property
	def projectname(self):
		return self.page().projectname

	def get_entity_type(self, entities):
		if not entities:
			raise qshot.ArgumentError('No entities specified')
		typ = [e['entity_type'] for e in entities]
		if len(set(typ)) > 1:
			raise qshot.ArgumentError('More than one entity type in list')
		return typ[0]

	def select(self, *args, **kwargs):
		"""Execute an Sql query - table, columns, where, group_by, order_by"""
		return self.api.select(*args, **kwargs)

	def validate(self, entity_type, column, value, entity=None):
		# validate_save entity_type  key
		#               Asset        code
		#               Take         status
		if entity_type=='Asset' and column=='code':
			message = ('Are you absolutely sure that you want to rename this asset?\n'
			           'If any work has been done on it, or tasks have already been\n'
			           'this may cause a lot of problems.\n\n'
			           'If you\'re currently setting up a new project, or are simply \n'
			           'adding some thingamaboob that you\'ve just modeled, you\'ll\n'
			           'probably be fine. Otherwise, talk to Jo first.')
			if not self.show_question(message):
				self.page().reloadGrid()
				return False

##		if column.endswith('_id') or column in ('seqname','shotname','projectname'):
##			message = ("Are you absolutely sure that you want to change the value"
##			           " of '%s'? Please only do this if you know what you're doing."
##			           " Otherwise, you may make Qshot explode") % column
##			if not self.show_question(message):
##				self.page().reloadGrid()
##				return False

		return True

	def set_value(self, entity_type, ids, key, value):
		"""Set value on given column on one or many rows"""
		return self.api.set_value(entity_type, ids, key, value)

	def set_task_value(self, link_type, link_id, step, callback=None, **kwargs):
		result = self.api.set_task_value(link_type, link_id, step, **kwargs)
		if callback:
			callback(result, link_type=link_type, link_id=link_id, step=step, **kwargs)

	def find(self, *args, **kwargs):
		return self.api.find(self, *args, **kwargs)

	# notebranch
	@property
	def notes(self):
		if not hasattr(self, '_notes'):
			import qshot.entities.note.note_application as nt
			self._notes = nt.NoteApplication(self)
		return self._notes

	#---------------------------------------------------------------------------
	# GUI interaction
	#---------------------------------------------------------------------------
	def __gui_interaction(): pass

	def page(self):
		return self.window.page()

	def selectedEntities(self, page=None):
		if not page:
			page = self.window.page()
		return page.selectedEntities()

	def register_widget(self, page_type, project_id, name, widget):
		self.THINGS.setdefault(name, {})
		self.THINGS[name].setdefault((page_type, project_id), [])
		self.THINGS[name][(page_type, project_id)].append(widget)

	# debug things
	def _shell_globals(self, print_=False):
		glob = {}#globals().copy()
		glob['app']  = self
		glob['qs']   = self.window
		glob['qshot']   = _qshot
		glob['page'] = lambda: self.window.current_page()
		glob['grid'] = lambda: self.window.current_page().GRID
		glob['controller'] = lambda: self.window.current_page().GRID.CONTROLLER
		glob['view'] = lambda: self.window.current_page().GRID.CONTROLLER.VIEW
		glob['subtabs'] = lambda: self.window.current_page().subtabs
		glob['noteWidget'] = lambda: self.window.current_page().note_edit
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

	def restart(self, exit=True, pyw=True, caller=''):
		self.window.setCursor(Qt.BusyCursor)
		QtCore.QTimer.singleShot(1000, lambda: self.window.setCursor(Qt.ArrowCursor))
		QtGui.QApplication.processEvents()
		try:
			qsettings = self.window.config_global.save()
			self.preferences2018.save()
			if not exit:
				qsettings.setValue('OVERRIDE_offset_window', True)
			_qshot._update_session_info('result','restart')
		except:
			pass
		pyfile = _qshot.ROOT_PACKAGE + "/qshot_main.pyw"
		if not pyw:
			pyfile = _qshot.ROOT + "/gui/main.py"
		os.startfile(pyfile)
		if exit:
			sys.exit(0)


	#---------------------------------------------------------------------------
	# GUI commands
	#---------------------------------------------------------------------------
	def __gui_commands(self): pass


	def copy_link(self, setClipboard=True, entities=None):
		tm = time.time()
		page = self.window.page()
		if page.view().isEditing:
			return
		if not entities:
			entities = page.selectedEntities()

		if setClipboard and not entities:
			self.show_warning('Nothing Selected', 'Copy Error')
			return
##		##import qshot.scratch
##		##reload(qshot.scratch)
##		##return qshot.scratch.copyLink(self, entities, setClipboard)
##
##		#if not all([e['entity_type'] in ('Shot','Asset','Version')]
##		if 'time_called' in kwargs:
##			' .-.-.-. copyLink start', round(time.time()-kwargs['time_called'])
##		tm = time.time()
##		if not entities:
##			entities = widget.currentPage().get_selected_entities()
		if not entities:
			return ''
		entity_type = set([x['entity_type'] for x in entities])

		if len(entity_type) > 1:
			self.show_warning('Can only copy one type of entity at a time')
		entity_type = entity_type.pop()

		projectname = set([x.get('projectname') for x in entities])
		ids = map(str, [x['id'] for x in entities])
		codes = [x['code'] for x in entities]
		len_codes = len(','.join(codes))

		links = ','.join(codes)
		link_attr = 'code'
		if len(links) > 60 \
		   or entity_type not in ('Sequence','Shot','Take','Asset'):
			links = ','.join(ids)
			link_attr = 'id'

		# eg qshot://hakkebakke/Shot/code=q008.7_s042.0
		#    qshot://hakkebakke/Shot/id=24645,26002,24648,24649 ...
		url = 'qshot://%s/%s/%s=%s' % (list(projectname)[0], entity_type, link_attr, links)

		if setClipboard:
			from qshot.qt import QtGui
			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(url)
			print ' .-.-.-. copyLink', round(time.time()-tm), 'done'

			urlText = url
			if len(url)>80:
				urlText = url[:80]+'...'
			message = ('<b>Copied URL for %i selected %s '
				       'to memory:</b><br>%s') \
				      % (len(entities), entity_type.lower()+'s', urlText)
			self.window.show_info_popup(message, 3000)
		return url

	def paste_link(self, *x):
		from qshot.qt import QtGui
		text = QtGui.QApplication.clipboard().text()
		if text.startswith('qshot://'):
			self.window.show_info_popup(('<b>Paste URL:</b><br>'+text), 2000)
			QtGui.QApplication.processEvents()

			projectname, entity_type, values = \
				text.strip().replace('qshot://','').split('/')
			self.window.setPage(entity_type, projectname,
			                    after_switch_args={'setUrl': text.strip()})
		else:
			self.window.show_info_popup(('No Qshot URL in memory'), 2000)
##		if secretArgument!=2309309:
##			raise Exception('Not supposed to happen')
##		import qshot.scratch
##		reload(qshot.scratch)
##		return qshot.scratch.pasteLink(self)

	def parse_link(self, url):
		projectname, entity_type, values = \
				url.strip().replace('qshot://','').split('/')
		values = [x.strip() for x in values.split(',')]
		if all([all([x.isdigit() for x in word]) for word in values]):
			values = map(int, values)
		return projectname, entity_type, values

	# callbacks
	#def tags_updated(self, view, column, editor, index, values):
	def tags_updated(self, colname, rowdata, values):
		"""Called from TagColumn and TagEditor after saving tags"""
		import qshot.gui.tagEditor2 as tageditor
		tageditor.application_refreshTagWidgets(self, colname, rowdata, values)



class ApiConnector(object):
	data_source = 'api'
	def __init__(self, app):
		self.app = app
		self._registry_find = []
		self._registry_set_value = []

	def select(self, table, columns, where, group_by='', order_by='code'):
		"""Execute an Sql query - table, columns, where, group_by, order_by"""
		import qshot.api.requests as req
		return req.select(table, columns, where, group_by, order_by, _secret_arg='3jkedjeie')

	def set_value(self, entity_type, ids, key, value):
		"""Set value on given column on one or many rows"""
		self._registry_set_value.append([entity_type, ids, key, value])
		import qshot.api.requests as req
		return req.set_value(entity_type, ids, key, value, _secret_arg='3jkedjeie')

	def find(self, *args, **kwargs):
		import qshot.api.find as find
		self._registry_find.append(args, kwargs)
		kwargs['_secret_arg'] = '3jkedjeie'
		return find.find(*args, **kwargs)

	def set_task_value(self, link_type, link_id, step, **kwargs):
		from qshot.sql.model import Task
		link_column = getattr(Task, link_type.lower()+'_id')
		tasks = Task.find(link_column==link_id, Task.step==step)
		if not tasks:
			import qshot.api.task as api_task
			task = api_task.create({'entity_type': link_type, 'id': link_id},
			                       step = step, **kwargs)
			return [task]
		else:
			for t in tasks:
				for k,v in kwargs.items():
					print('%s - %s: %s=%s' % (c.GALLERY_SET_TASK_STATUS, t,k,v))
					setattr(t, k, v)
			tasks[0].commit()
			return tasks
