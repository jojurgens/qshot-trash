from __future__ import print_function
import os, sys, time
import warnings

import qshot.core
import qshot as _qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.commands as _qshot_commands
from qshot import Path
import qshot.loggers2 as loggers

class QshotApp(qshot.core.Application):
	_app_id_2018 = ['Qshot', qshot.__id2__]

	_beta = {
	    'use_view_under_mouse': False
	}
	_preference_defaults = {'pref_from_QshotApp': 'barf'}

	def __init__(self, appx=None, widget=None, projectname='', errorlogger='',
	             name='', id_2018=None, **gui_args):
		assert name==''
		assert appx is None
		if qshot.EXECUTABLE not in ('maya', 'nuke', 'rv'):
			assert widget is None

		self.gui_args = gui_args
		qshot.core.Application.__init__(self, appx, widget, projectname,
		                                errorlogger=errorlogger, id_2018=id_2018) # super
		#self.APPS = {'BatchGuiApp':[]}

		# WingIDE helpers
		from qshot.gui.main import QshotWindow
		isinstance(self.window, qshot.gui.main.QshotWindow)


	def thumbnail_command(self, operation, entities, callback=None):
		#self.__log.debug(u"EntityPage.cmd_thumbnail_command(operation='%s')" % operation)
		import qshot.thumbnail as thm
		entity_type = self.get_entity_type(entities)

		if operation in ('height', 'width', 'longest'):
			return thm.refresh_thumbnails(entity_type, entities, operation)

		elif operation=='crop':
			import qshot.qt.mediaviewer.cropimage as crop
			for e in entities:
				crop.cropThumbnail(self.window, e, callback)

		elif operation in ('clear', 'clear_thumbnail'):
			return thm.clear_thumbnails(entities)

		elif operation=='refresh':
			return thm.refresh_thumbnails(entity_type, entities)


	#---------------------------------------------------------------------------
	# API
	#---------------------------------------------------------------------------
	def __api(self): pass

	@property
	def projectname(self):
		return self.page().projectname

	def get_entity_type(self, entities):
		if not entities:
			raise qshot.exc.ArgumentError('No entities specified')
		typ = [e['entity_type'] for e in entities]
		if len(set(typ)) > 1:
			raise qshot.exc.ArgumentError('More than one entity type in list')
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
			return self.window.currentPage()

	def selectedEntities(self, page=None):
		if not page:
			page = self.window.currentPage()
		return page._pageSelectedEntities()

	def restart(self, exit=True, pyw=None, caller=''):
		self.window.setCursor(Qt.BusyCursor)
		QtCore.QTimer.singleShot(1000, lambda: self.window.setCursor(Qt.ArrowCursor))
		QtGui.QApplication.processEvents()
		if pyw is None:
			pyw = 'qshot-de2v' not in __file__

		qsettings = self.window.config_global.save()
		self.preferences2018.save_preferences()
		if not exit and qsettings:
			qsettings.setValue('OVERRIDE_offset_window', True)

		pyfile = (_qshot.PACKAGE_ROOT + "/qshot_main.pyw" if pyw
		          else _qshot.ROOT + "/gui/main.py")
		os.startfile(pyfile)
		if exit:
			sys.exit(0)

	def __commands(self): pass
	# Not completely sure if we want this directly on app - we'll see

	def open_dir(self, entities, selected_task_step=''):
		if not entities:
			self.gui.show_warning('Nothing selected.')
			return
		import qshot.actions.open_dir as ac
		ac.open_dir(app = self,
	                window = self.window,
	                page = self.window.currentPage(),
	                entities = entities,
		            selected_task_step = selected_task_step)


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

		app = scan_footage.BatchGuiApp(self.app, self.window, project, # APP OK 2018-10-27
		                                what = operation, shots = entities)
		app.build_gui()
		self.register_thing('BatchGuiApp', app)
		app.window.show()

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

		import qload.application as pub_app
		self.pubAPP = pub_app.PublishApp(self.app, self.window)
		self.pubAPP.show()

		if self.window:
			self.setArrowCursor()

		if showSplashScreen:
			import qshot.core
			splashcreen.hide()
			splashcreen.deleteLater()
		if exec_:
			qapp = QtGui.QApplication.instance()
			qapp.exec_()


	def scan_movies(self, project=None, entities=None, page=None, **xx):
		entities = entities or self.app.selectedEntities()
		project = project or entities[0]['project']

		cmd = (r'{python} {root}\scripts\maintenance\scan_movies.py {projectname}'
		       .format(python=qshot._PYTHON, root=qshot.PACKAGE_ROOT, projectname=project['code']))

		bat = Path().tempfile(suffix='.bat').write(cmd)
		print(bat)
		if _qshot.DEBUGMODE:
			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(cmd)
		bat.startfile()

	#---------------------------------------------------------------------------
	# GUI commands
	#---------------------------------------------------------------------------
	def __gui_commands(self): pass

	# callbacks
	## 2020-07-05 @tags-refactor/cleanup
	##def tags_updated(self, colname, rowdata, values):
	##	"""Called from TagColumn and TagEditor after saving tags"""
	##	import qshot.gui.widgets.tagEditor as tageditor
	##	tageditor.application_refreshTagWidgets(self.app, colname, rowdata, values)

	def _shell_globals(self, get_doc=False):
		if get_doc:
			glob, doc = super(Gui, self)._shell_globals(get_doc=get_doc)
		else:
			glob = super(Gui, self)._shell_globals(get_doc=get_doc)

		glob['page']       = lambda: self.window.currentPage()
		glob['grid']       = lambda: self.window.currentPage().pageGrid
		glob['view']       = lambda: self.window.currentPage().pageGrid.VIEW

		if get_doc:
			doc.extend([
			'page()        currently loaded page',
			"grid()        Current page's grid",
			"view()        Current page grid's TreeView"])
			return glob, doc
		return glob


	#---------------------------------------------------------------------------
	# COMMANDS
	#---------------------------------------------------------------------------
	def __commands(self): pass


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

import qshot.core.preferences

_PREFSLOG = loggers.getLogger('qshot.PREFS.qshot.application')
class QshotPreferences(qshot.core.preferences.Preferences):
	_preference_defaults = {
	    'mediaviewer': {
	        'volume': 0,
	        'play_audio': True,
	        'auto_play': True,
	        'loop': True,
	        'drittkula': 123
	    },
	    'dritesuppa': 123,
	    'tryne': {
	        'basje': 'rompe'
	    },
	    'playPrefs': {
	            'play_with':       'rv',
	            'FOO': 1,
	            'FOOBARF': [1,2,3],
	            'fullscreen':      False,
	            'quicktime_in_rv': True,
	            'session_beta':    True,
	            'format':          'proxy',
	            'play_audio':      True,
	            'rvpush':          'set',
	            'skip_omit':       False,
	            'skip_subshots':   False,
	            'faster_server':   False,
	            #qshot.constants.RV_FAST: False,
	            'audio_offset':     0,
	            'take_version':     '1k',
	            'matte':            (None,None),
	            'playback_range':   {},
	            'handle_length':    {'default': (2,2),
	                                 'solan':   {'default': (6,6)},
	                                 'solan2': {
	                                     'animatic': (0,0),
	                                     'default': (10,10)
	                                  },
	                                 'hakkebakke': {
	                                     'animatic': (0,0),
	                                     'default': (10,10)
	                                  },
	                                 'knutsen': {
	                                     'default': (2,2),
	                                     'layout': (2,2),
	                                 }}}
	    }

	##def __init__(self, *args, **kwargs):
	##	super(QshotPreferences, self).__init__(*args, **kwargs)

QshotApp._cls_preferences = QshotPreferences


class EntityWindowApp(QshotApp):
	id_2018 = qshot.__id2__, 'EntityWindowApp'
	name = 'AssetWindow'
EntityWindowApp._cls_preferences = QshotPreferences

class EntityWindow(QtGui.QDialog):
	def __init__(self, parent, pageClass, conditions=None, projectname='kardemommeby',
				 hideOnClose=False,  **kwargs):
		super(EntityWindow, self).__init__(parent)
		self.resize(kwargs.pop('width', 1280), kwargs.pop('height', 800))

		self._tm = time.time()
		self.app18 = qshot.connect_app2018(self, EntityWindowApp(), 'EntityWindow')
		self.conditions = conditions or {}
		self.hideOnClose = hideOnClose

		from qshot.gui.main_config import GuiConfig
		self.config_global = GuiConfig(self, self.app18)
		self.config_global.mainwindow_instance = self
		project = self.app18.set_project(projectname)

		args = dict(parent     = self,
		            APPX        = self.app18,
		            project     = project,
		            app_id      = None, # deprecating
		            config_page = kwargs.pop('config_page', None),
		            gridConfig  = kwargs.pop('gridConfig', None),
		            subTab      = False,
		            initialView = kwargs.pop('initialView', None),
		            parentPage  = None,
		            objectName2018 = 'standalone/%s' %  pageClass.page_type,
		            **kwargs)
		self.page = pageClass(**args)
		self.app18.window = self
		self.mainLayout = QtGui.QHBoxLayout(self)
		self.mainLayout.addWidget(self.page.widget)
		self.page.buildPage()

	def showEvent(self, event):
		super(EntityWindow, self).showEvent(event)
		self.page.loadManager.gigaLoad(self.conditions)

	def close(self):
		if self.hideOnClose:
			return
		super(EntityWindow, self).close()

	@classmethod
	def launch(cls, pageClass, **kwargs):
		import qshot.qt.launch
		instance = qshot.qt.launch.launch(cls, dark=True, pageClass=pageClass, **kwargs)
		return instance

	@classmethod
	def asset(cls, **kwargs):
		import qshot.entities.project.page.project_page as page
		cls.launch(page.Page, **kwargs)

	@classmethod
	def project(cls, **kwargs):
		import qshot.entities.project.page.project_page as page
		cls.launch(page.Page, **kwargs)

	@classmethod
	def asset(cls, **kwargs):
		import qshot.entities.asset.page.asset_page as page
		cls.launch(page.Page, **kwargs)

	@classmethod
	def shot(cls, **kwargs):
		import qshot.entities.shot.page.shot_page as page
		return cls.launch(page.Page, **kwargs)

	@classmethod
	def slate(cls, **kwargs):
		import qshot.entities.slate.page.slate_page as page
		cls.launch(page.Page, **kwargs)

	@classmethod
	def task(cls, **kwargs):
		import qshot.entities.task.page.task_page as page
		cls.launch(page.Page, **kwargs)

	@classmethod
	def user(cls, **kwargs):
		import qshot.entities.user.page.user_page as page
		cls.launch(page.Page, **kwargs)

	@classmethod
	def candidate(cls, **kwargs):
		import qshot.entities.candidate.page.candidate_page as page
		cls.launch(page.Page, **kwargs)

	def currentPage(self):
		return self.page


if __name__=='__main__':
	import time
	tm = time.time()
	EntityWindow.asset(sysexit=False)
	EntityWindow.shot(sysexit=False)
	EntityWindow.task(sysexit=False)
	#sEntityWindow.user(sysexit=False)
	EntityWindow.candidate()
	print('BUILD WINDOW', round(time.time()-tm, 3))
