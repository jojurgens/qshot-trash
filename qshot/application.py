from __future__ import print_function
import os, sys, time
import warnings

import qshot.core
import qshot as _qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.commands as _qshot_commands
from qshot import Path
import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)

class QshotApp(qshot.core.Application):
	#__id__ = ('qScripts','QshotApp_%s%s-b' \
	#           % (_qshot.__version__, ('', '_maya')['maya' in sys.executable]))

	# @app-id-mess:
	# Refactoring to use _app_id_2018 (temporary name, of course)
	# See C:\qvisten_pipeline\qshot-dev\qshot\apps\published\test_gridConfig.py
	_app_id_2018 = ['Qshot', qshot.__id2__]

	_beta = {
	    'use_view_under_mouse': False
	}

	_preference_defaults = {
	    'widgets':{},
	    'mediaviewer': {
	        'volume': 0,
	        'play_audio': True,
	        'auto_play': True,
	        'loop': True
	    },
	}

	def __init__(self, appx=None, widget=None, projectname='', errorlogger='',
	             name='', id_2018=None, **gui_args):
		assert name==''
		assert appx is None
		if qshot.EXECUTABLE not in ('maya', 'nuke'):
			assert widget is None
##		self.app_id = self.__id__
##		if name:
##			self.__name__ = name
##		self.id = self.__id__
		self.gui_args = gui_args
		qshot.core.Application.__init__(self, appx, widget, projectname,
		                                errorlogger=errorlogger, id_2018=id_2018) # super
		#self.APPS = {'BatchGuiApp':[]}

		# WingIDE helpers
		from qshot.gui.main import QshotWindow
		isinstance(self.window, qshot.gui.main.QshotWindow)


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


	def set_task_value(self, link_type, link_id, step, callback=None, **kwargs):
		result = self.api.set_task_value(link_type, link_id, step, **kwargs)
		if callback:
			callback(result, link_type=link_type, link_id=link_id, step=step, **kwargs)

	def load(self, *args, **kwargs):
		return self.reader.load(*args, **kwargs)

	#---------------------------------------------------------------------------
	# GUI interaction
	#---------------------------------------------------------------------------
	def __gui_interaction(): pass

	def page(self):
		if self.window:
			try:
				return self.window.page()
			except TypeError:
				return self.window.page

	def selectedEntities(self, page=None):
		if not page:
			page = self.window.page()
		return page.selectedEntities()

	def restart(self, exit=True, pyw=True, caller=''):
		self.window.setCursor(Qt.BusyCursor)
		QtCore.QTimer.singleShot(1000, lambda: self.window.setCursor(Qt.ArrowCursor))
		QtGui.QApplication.processEvents()
		try:
			qsettings = self.window.config_global.save()
			self.preferences2018.save()
			if not exit:
				qsettings.setValue('OVERRIDE_offset_window', True)
		except:
			pass
		pyfile = _qshot.ROOT_PACKAGE + "/qshot_main.pyw"
		if not pyw:
			pyfile = _qshot.ROOT + "/gui/main.py"
		os.startfile(pyfile)
		if exit:
			sys.exit(0)


class Gui(qshot.core.Gui):

	@property
	def notes(self): # note branch
		if not hasattr(self, '_notes'):
			import qshot.entities.note.note_application as nt
			self._notes = nt.NoteApplication(self)
		return self._notes

	def _show_shabang_kaboohm(self, operation, args):
		entities = args['entities']
		import qshot.apps.footage.scan_footage as scan_footage

		project = {'id':entities[0]['project']['id'],
		           'code':entities[0]['project']['code'],
		           'path_root':entities[0]['project']['path_root']}
		entities = [{'id':x['id'],
		             'code':x['code']} for x in entities]

		appx = scan_footage.BatchGuiApp(self.app, self.window, project, # app ok
		                                what = operation, shots = entities)
		self.register_thing('BatchGuiApp', appx)
		appx.window.show()

	def scan_versions(self, args):
		return self._show_shabang_kaboohm('export_versions_dialog', args)

	def export_movies(self, args):
		return self._show_shabang_kaboohm('export_movie_dialog', args)

	def import_take(self, args):
		from qshot.sm.footage.import_take_gui import ImportTakeDialog
		gui = ImportTakeDialog(self.window,
		                       args['target_take'])
		self.register_thing('import_take', gui)
		gui.resize(1000,700)
		gui.show()

		#self.THINGS.setdefault(name, [])
		#self.APPS.setdefault(name, [])
		# use weakref here?
		# some kind of handling when closing?
		self.register_thing('BatchGuiApp', appx.window)
		return appx

	def show_qload(self, parent, showSplashScreen=True, exec_=True):
		if showSplashScreen:
			from qshot.core.application import _show_splashscreen
			splashcreen  = _show_splashscreen('qshot_loader.jpg')
		if self.window:
			self.setBusyCursor(2000)

		import qshot.apps.published.application as pub_app
		self.pubAPP = pub_app.PublishApp(self.app, self.window) # app ok
		self.pubAPP.show()

		if self.window:
			self.setArrowCursor()

		if showSplashScreen:
			import qshot.core
			splashcreen.hide()
			splashcreen.deleteLater()
		if exec_:
			self.qapplication().exec_()


	def scan_movies(self, project=None, entities=None, page=None, **xx):
		entities = entities or self.selectedEntities(page)
		project = project or entities[0]['project']
		cmd = (qshot.PYTHON + _qshot.ROOT + '/api/movie.py ' + project['code'])

		bat = Path().tempfile(suffix='.bat').write(cmd)
		print(bat)
		if _qshot.USERNAME in ('jo','joju'):
			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(cmd)
		bat.startfile()


	#---------------------------------------------------------------------------
	# GUI commands
	#---------------------------------------------------------------------------
	def __gui_commands(self): pass


	def copy_link(self, setClipboard=True, entities=None):
		tm = time.time()
		page = self.window.page()
		if page.pageGrid.view().isEditing:
			return
		if not entities:
			entities = page.selectedEntities()

		if setClipboard and not entities:
			self.show_warning('Nothing Selected', 'Copy Error')
			return
##		##import qshot.scratch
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
			print(' .-.-.-. copyLink {0:.3f} done'.format(time.time()-tm))

			urlText = url
			if len(url)>80:
				urlText = url[:80]+'...'
			message = ('<b>Copied URL for %i selected %s '
				       'to memory:</b><br>%s') \
				      % (len(entities), entity_type.lower()+'s', urlText)
			self.showPopup(message, 3000)
		return url

	def paste_link(self):
		from qshot.qt import QtGui
		text = QtGui.QApplication.clipboard().text()
		if text.startswith('qshot://'):
			self.showPopupThing('<b>Paste URL:</b><br>'+text, 2000)
			QtGui.QApplication.processEvents()

			projectname, entity_type, values = \
				text.strip().replace('qshot://','').split('/')
			self.window.windowSetPage(entity_type, projectname,
			                          after_switch_args={'setUrl': text.strip()})
		else:
			self.showPopupThing('No Qshot URL in memory', 2000)
##		if secretArgument!=2309309:
##			raise Exception('Not supposed to happen')
##		import qshot.scratch
##		return qshot.scratch.pasteLink(self)

	def parse_link(self, url):
		projectname, entity_type, values = \
				url.strip().replace('qshot://','').split('/')
		values = [x.strip() for x in values.split(',')]
		if all([all([x.isdigit() for x in word]) for word in values]):
			values = map(int, values)
		return projectname, entity_type, values

	# callbacks
	def tags_updated(self, colname, rowdata, values):
		"""Called from TagColumn and TagEditor after saving tags"""
		import qshot.gui.tagEditor2 as tageditor
		tageditor.application_refreshTagWidgets(self, colname, rowdata, values)

	def _shell_globals(self, print_=False):
		glob = super(Gui, self)._shell_globals(print_=False)

		glob['page']       = lambda: self.window.page()
		glob['grid']       = lambda: self.window.page().pageGrid
		glob['view']       = lambda: self.window.page().pageGrid.VIEW
		glob['subtabs']    = lambda: self.window.page().subtabs
		glob['noteWidget'] = lambda: self.window.page().note_edit
		#glob['refreshGlobals'] = self._shell_globals
		if print_:
			print (("""Welcome to the Qshot Shell.
A couple of globals have been set automatically - press the Refresh Globals button to update:
app/qs        The main app          {app}
gui           app.gui               {gui}
qshot         qshot package         {qshot}
page()        currently loaded page
data()        afffafa
subtabs()     {subtabs}
noteWidget()  noteWidget
controller()  controller
view()        view
viewManager() viewManager
""").format(**glob))
		return glob


	#---------------------------------------------------------------------------
	# COMMANDS
	#---------------------------------------------------------------------------
	def __commands(self): pass

	def open_dir(self, entities):
		#self.__log.debug(u"EntityPage.cmd_open_dir(paths='%s')" % paths)
		page = self.window.page()
		entity_type = self.app.get_entity_type(entities)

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
				takedata = qshot.core.compatibility.entity_dict(e)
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

	def _command_open_dir(self, entity_type, entity, projectpaths=None, callback=None):
		_qshot_commands.open_dir(entity_type, entity, projectpaths, callback)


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

	_vlc_widget = None
	_destroy_vlc = True
	def vlc_widget(self, parent, showFilmstrip=False):
		from qshot.qt.mediaviewer.vlc import PlayerWidget, PlayerWithFilmstrip
		widget_class = PlayerWithFilmstrip if showFilmstrip else PlayerWidget
		parent = self.window
		if self._destroy_vlc:
			widget = widget_class(parent, self.app)
			return widget
		elif not self._vlc_widget:
			self.__class__._vlc_widget = widget_class(parent, self)
		return self._vlc_widget

QshotApp._gui_class = Gui

class DataReader(QtCore.QObject):
	def __init__(self, appx):
		self.appOld = appx
		isinstance(appx, QshotApp)
		self.api = appx.api


	def load(self, entity_type, project, basicfilters, conditions,
	         step = '',
	         LOAD_ID = None,
	         limit = None,
	         caller = '',
	         query_name = '',
	         reader_call_balooba  =  '',
	         loadObject=None):

		caller += 'App.reader.load> '

		# SHOT
		if entity_type=='Shot':
			import qshot.reader_new as read3
			result = read3.find_shots(project = project['code'],
			                          step = step,
			                          caller = caller,
			                          query_name = query_name,
			                          #LOAD_ID = LOAD_ID,
			                          **filters)
			return result

		if entity_type == 'Config':
			return get_dbconfig(filters, loadObject)

		if filters == -1: # no_value break
			raise Exception('-1')
			filters = {}
		elif filters == _qshot.NO_VALUE:
			warnings.warn('load filters not set')
			filters = {}
		filters = filters or {}

		if project == 'Qvisten': # hack
			project = 'All'

		if isinstance(project, basestring):
			projectname = project
		else:
			projectname = project['code']

		# CUT
		if entity_type == 'Cut':
			raise qshot.ArgumentError('Cut')

		# PLAYLIST
		if entity_type == 'Playlist':
			return find_playlist(filters)

		# SEQUENCE
		elif entity_type=='Sequence':
			result = api.find('Sequence', filters,
			                  projectname=projectname,
			                  query_name=query_name)
			result.execute(True, caller)

		# TAKE
		elif entity_type=='Take':
			raise Exception('NEW STYLE FUCKMONKEY')

		# VERSION
		elif entity_type=='Version':
			# 2015-12-28 - pray that we dont need projectname, cause Task page
			# doesn't have it - project=projectname,
			result = read3.READ_find_versions(query_name=query_name, **filters)

		# PROJECT
		elif entity_type=='Project':
			import qshot.entities.project.find as project_find
			result = project_find.find(filters, query_name=query_name)

		# TASK
		elif entity_type=='Task':
			result = read3.find_tasks(filters, limit=limit, query_name=query_name)

		# ASSETFILE
		elif entity_type==qshot.constants.GALLERY:
			result = api.gallery.find(query_name=query_name,
			                          **filters)#query_name = 'GET_FUCKSHIT Gallery',

##		# MOVIE
##		elif entity_type=='Movie':
##			result = api.find('Movie', filters,
##			                  query_name=query_name)

		# OTHERS
		else:
			if entity_type not in ('Asset','Movie','Computer'):
				raise Exception('yeah okay') # just checkin'
			for k in ['custom_search_filter', 'with_path', 'with_thumbnail']:
				filters.pop(k, None)
			if not filters and not projectname:
				raise qshot.FilterError('This would have been a biiiiig query. Try some filters!')
			result = api.find(entity_type, filters, project = projectname, query_name=query_name)

		return result
##		# OTHERS
##		else:
##			if isinstance(filters, int):
##				raise TypeError('filters is int')
##			queryset = api.query.QuerySet(entity_type,
##			                              query_name=query_name,
##			                              project = projectname,
##		                                  **filters)
##
##			records = queryset.query.all()
##			result = [e.extract() for e in records]
##
##			# temp hack here, haha
##			for i, e in enumerate(result):
##				for k, v in e.items():
##					if 'path' in k and isinstance(v,basestring) \
##					   and '\\' in v and not v.startswith('\\'):
##						e[k] = v.replace('\\','/')
##		return result




import qshot.application


class EntityWindowApp(QshotApp):
	__id__ = ('qScripts','AssetWindow')
	name = 'AssetWindow'

class EntityWindow(QtGui.QMainWindow):
	def __init__(self, parent, pageClass, **kwargs):
		super(EntityWindow, self).__init__(parent)
		self._tm = time.time()
		self.app18 = qshot.connect_app2018(self, EntityWindowApp(), 'EntityWindow')

		from qshot.gui.main_config import GuiConfig
		self.config_global = GuiConfig(self, self.app18)
		self.config_global.mainwindow_instance = self
		project = self.app18.set_project('sabeltann')

		if pageClass._refactor_page_constructor:
			args2 = dict(parent     = self,
			             APPX        = self.app18,
			             project     = project,
			             app_id      = None, # deprecating
			             config_page = kwargs.pop('config_page', None),
			             gridConfig  = kwargs.pop('gridConfig', None),
			             subTab      = False,
			             initialView = kwargs.pop('initialView', None),
			             parentPage  = None,
			             name2017    =  'standalone/%s' %  pageClass.page_type,
			             **kwargs)
			self.page = pageClass(**args2)
		else:
			self.page = pageClass(self, self.app18,
				                  project = project,
			                      objectName2018 = 'objectName2018',
				                  projectname = project['code'],
				                  config_global = self.config_global)
		self.app18.window = self
		self.setCentralWidget(self.page.widget)
		self.resize(1200, 900)
		self.page.buildPage()

	def showEvent(self, event):
		super(EntityWindow, self).showEvent(event)
		##print('SHOW WINDOW {0:.3f} seconds'.format(time.time()-tm))
		self.page.loadManager.load()

	@classmethod
	def launch(cls, pageClass, **kwargs):
		import qshot.qt.launch
		##import qshot.startup
		##qshot.startup._save_session_info()
		qshot.qt.launch.launch(cls, dark=True, pageClass=pageClass, **kwargs)

	@classmethod
	def asset(cls, **kwargs):
		import qshot.entities.asset.page.asset_page as page
		cls.launch(page.Page, **kwargs)

	@classmethod
	def shot(cls):
		import qshot.entities.shot.page.shot_page as page
		cls.launch(page.Page)

	@classmethod
	def task(cls, **kwargs):
		import qshot.entities.task.page.task_page as page
		cls.launch(page.Page, **kwargs)

	@classmethod
	def user(cls):
		import qshot.entities.user.page.user_page as page
		cls.launch(page.Page)


##class __xxxx:
##	def set_task_value(self, link_type, link_id, step, **kwargs):
##		from qshot.sql.model import Task
##		link_column = getattr(Task, link_type.lower()+'_id')
##		tasks = Task.find(link_column==link_id, Task.step==step)
##		if not tasks:
##			import qshot.api.task as api_task
##			task = api_task.create({'entity_type': link_type, 'id': link_id},
##			                       step = step, **kwargs)
##			return [task]
##		else:
##			for t in tasks:
##				for k,v in kwargs.items():
##					print('set_task_value', t,k,v)
##					setattr(t, k, v)
##			tasks[0].commit()
##			return tasks

# leftovers from QshotApp
"""


	def __resubmit_comp_render(self, entities, batch, create_new_version): # FIXME 7663 crappy signal_command
		#entities = kwargs['entities']#.get('entities', self.selectedEntities(page))
		if not batch:
			self.gui.show_warning('Gui render on farm not implemented')
			return
		import qshot.sm.nuke.resubmit_comp_render as resubmit
		resubmit.resubmit_comp_render(entities, batch, create_new_version, self)


	#---------------------------------------------------------------------------
	# COMMANDS
	#---------------------------------------------------------------------------
	def __commands(self): pass

	# 2.6.9 > 3.0 fix merge:

			elif entity_type == 'Take':
			import qshot
			import qshot.programs.dragon.paths as dragon_paths
			paths = []
			for e in entities:
				takedata = qshot.core.compatibility.entity_dict(e)
				drpath = dragon_paths.get_paths(**takedata)
				drpath = dragon_paths.local_machine_hack(drpath)
				paths.append(drpath['take_dir'])

	def open_dir(self, entities):
		#self.__log.debug(u"EntityPage.cmd_open_dir(paths='%s')" % paths)
		page = self.window.currentPage()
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
					self.gui.show_warning('Could not find folder\n' + missing[0])
				else:
					self.gui.show_warning('Could not find folders\n' + '\n'.join(missing))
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
				drpath = dragon_paths.get_paths(**takedata)
				drpath = dragon_paths.local_machine_hack(drpath)
				paths.append(drpath['take_dir'])

		elif (entity_type == 'Asset'
		      or entity_type=='Task' and entities[0]['link_type']=='Asset'): # @open_dir_2018
			  # from 2.7 - not sure if this belongs here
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
		qshot_commands.open_dir(entity_type, entity, projectpaths, callback)x

"""

if __name__=='__main__':
	import time
	tm = time.time()
	EntityWindow.asset()
	EntityWindow.shot()
	print('BUILD WINDOW', round(time.time()-tm, 3))
