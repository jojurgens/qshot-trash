from __future__ import print_function
import os, sys, time
import warnings

import qshot.core
import qshot.core.gui
import qshot as _qshot
try:
	from qshot.qt import QtGui, QtCore, Qt
except ImportError:
	print('Could not import Qt')
from qshot import Path
from qshot import loggers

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

		self.gui_args = gui_args
		qshot.core.Application.__init__(self, appx, widget, projectname,
		                                errorlogger=errorlogger, id_2018=id_2018) # super
		#self.APPS = {'BatchGuiApp':[]}

		# WingIDE helpers
		from qshot.gui.main import QshotWindow
		isinstance(self.window, qshot.gui.main.QshotWindow)


	def thumbnail_command(self, operation, entities, callback=None):
		qshot.RAISE_HELL('old app thumbnail_command()')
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
		qshot.RAISE_HELL('old app projectname()')
		return self.page().projectname

	def get_entity_type(self, entities):
		qshot.RAISE_HELL('old app get_entity_type()')
		if not entities:
			raise qshot.exc.ArgumentError('No entities specified')
		typ = [e['entity_type'] for e in entities]
		if len(set(typ)) > 1:
			raise qshot.exc.ArgumentError('More than one entity type in list')
		return typ[0]

	def set_task_value(self, link_type, link_id, step, callback=None, **kwargs):
		qshot.RAISE_HELL('old app set_task_value()')
		result = self.api.set_task_value(link_type, link_id, step, **kwargs)
		if callback:
			callback(result, link_type=link_type, link_id=link_id, step=step, **kwargs)

	def load(self, *args, **kwargs):
		qshot.RAISE_HELL('old app load()')
		return self.reader.load(*args, **kwargs)

	#---------------------------------------------------------------------------
	# GUI interaction
	#---------------------------------------------------------------------------
	def __gui_interaction(): pass

	def page(self):
		#qshot.RAISE_HELL('old app page()')
		if self.window:
			return self.window.currentPage()

	def selectedEntities(self, page=None):
		qshot.RAISE_HELL('old app selectedEntities()')
		if not page:
			page = self.window.currentPage()
		return page._pageSelectedEntities()

	def restart(self, exit=True, pyw=None, caller=''):
		qshot.RAISE_HELL('old app restart()')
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
		qshot.RAISE_HELL('old app open_dir()')
		if not entities:
			self.gui.show_warning('Nothing selected.')
			return
		if entities[0]['entity_type']=='Version':
			import qshot.filesys.open_dir_2021 as ac
			ac.open_dir_2021(entities)
		else:
			import qshot.filesys.open_dir as ac
			ac.open_dir(app = self,
						window = self.window,
						page = self.window.currentPage(),
						entities = entities,
						selected_task_step = selected_task_step)


class Gui(qshot.core.gui.Gui):

	@property
	def notes(self): # note branch
		qshot.RAISE_HELL('old app.gui notes()')
		if not hasattr(self, '_notes'):
			import qshot.entities.note.note_application as nt
			self._notes = nt.NoteApplication(self)
		return self._notes
	"""
	def _show_shabang_kaboohm(self, operation, args):
		entities = args['entities']
		import qshot.apps.scan_versions.gui as gui

		project = {'id':entities[0]['project']['id'],
		           'code':entities[0]['project']['code'],
		           'path_root':entities[0]['project']['path_root']}
		entities = [{'id':x['id'],
		             'code':x['code']} for x in entities]

		app = gui.BatchGuiApp(self.app, self.window, project, # APP OK 2018-10-27
							  what = operation, shots = entities)
		app.build_gui()
		self.register_thing('BatchGuiApp', app)
		app.window.show()

	def scan_versions(self, args):
		return self._show_shabang_kaboohm('export_versions_dialog', args)

	def export_movies(self, args):
		return self._show_shabang_kaboohm('export_movie_dialog', args)
	"""
	def show_qload(self, parent, showSplashScreen=True, exec_=True):
		qshot.RAISE_HELL('old app.gui show_qload()')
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
		qshot.RAISE_HELL('old app.gui scan_movies()')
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
	##	"""Called from TagColumn1 and TagEditor1 after saving tags"""
	##	import qshot.gui.widgets.tagEditor as tageditor
	##	tageditor.application_refreshTagWidgets(self.app, colname, rowdata, values)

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
	        'HELLO': 1238937821,
	        'play_audio': True,
	        'auto_play': True,
	        'loop': True
	    },
	    'quickplay': {
	        'auto_load': True,
	        'play_what': 'selected',
	        'dialog_size': (1200, 800),
	        'audio_volume': 50
	    },
	    'playPrefs': {
	            'PLAYBACK_BETA_2023': False,
	            'play_mov_2022':   False,
	            'play_with':       'rv',
	            'fullscreen':      False,
	            'format':          'proxy',
				'prioritize_mov':  True,
	            'play_audio':      True,
	            'fastloadmov':     False,
	            'animatic_imseq':  True,
	            'rvpush':          'set',
	            'skip_omit':       False,
	            'skip_subshots':   False,
	            'audio_offset':     0,
	            'take_version':     '1k',
	            'matte':            (None,None),
	            'playback_range':   {},
				'play_handles':     False,
	            'hEllO':            'QshotPreferences.playPrefs',
				'no_more_stupid_mayamovs': True,
				'fuck_mov_playback': True,
	            'filter_steps':     None,
	            'filter_step_groups':{
	                'anim': ['previs', 'layout', 'block', 'anim'],
	                'render': ['light', 'preview', 'render', 'comp']},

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
		if qshot.database_config().sqlite:
			projectname = 'demo_project'
		project = self.app18.set_project(projectname)

		qclock_app_hack = kwargs.pop('QCLOCK_OVERRIDE_APP', None)
		args = dict(parent     = self,
					APPX        = qclock_app_hack or self.app18,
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
		if not qclock_app_hack:
			self.app18.window = self
		self.mainLayout = QtGui.QHBoxLayout(self)
		self.mainLayout.addWidget(self.page.widget)
		self.page.buildPage()

	def showEvent(self, event):
		super(EntityWindow, self).showEvent(event)
		if self.conditions or self.page.config_page.auto_load:
			self.page.loadManager.gigaLoad(self.conditions)

	def close(self):
		if self.hideOnClose:
			return
		super(EntityWindow, self).close()

	@classmethod
	def launch(cls, pageClass, exec_=True, icon=None, windowTitle='', **kwargs):
		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
		qshot._RUNNING_QLOAD_FILTHY_MAP_ENTITY_HACK = True # auto map entity
		try:
			from qshot.qt.launch import launch
		except ImportError:
			from qshot.qt.window import launch

		instance = launch(cls, dark=True, pageClass=pageClass,
						  exec_=False, **kwargs)
		if kwargs.get('QCLOCK_OVERRIDE_APP'):
			return instance
		if icon:
			instance.setWindowIcon(icon)
		else:
			from qshot import icons2
			instance.setWindowIcon(icons2.film.clapper_green.QIcon)
		instance.setWindowTitle(windowTitle or instance.page.page_type)

		from qshot.lib.qdebug import widgets
		widgets.make_debug_hotkeys(instance)

		if exec_:
			from qshot.qt import set_windows_app_id
			set_windows_app_id('EntityWindow')
			qapp.exec_()
		return instance

	@classmethod
	def asset(cls, **kwargs):
		from qshot.entities.project.page import project_page as page
		return cls.launch(page.Page, **kwargs)

	@classmethod
	def project(cls, **kwargs):
		from qshot.entities.project.page import project_page as page
		return cls.launch(page.Page, **kwargs)

	@classmethod
	def asset(cls, **kwargs):
		from qshot.entities.asset.page import asset_page as page
		return cls.launch(page.Page, **kwargs)

	@classmethod
	def shot(cls, **kwargs):
		from qshot.entities.shot.page import shot_page as page
		return cls.launch(page.Page, **kwargs)

	@classmethod
	def slate(cls, **kwargs):
		from qshot.entities.slate.page import slate_page as page
		return cls.launch(page.Page, **kwargs)

	@classmethod
	def task(cls, exec_=True, **kwargs):
		from qshot.entities.task.page import task_page as page
		instance = cls.launch(page.Page, exec_=exec_, **kwargs)
		return instance

	@classmethod
	def taskwork(cls, exec_=True, **kwargs):
		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
		from qshot import icons2
		from qshot.entities.taskwork.page import taskwork_page as page
		instance = cls.launch(page.Page, exec_=exec_,
							  icon=icons2.Icon(r'C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/'
											   'icons/icons/clocks/pngaaa.com-329592.png').QIcon,
							  **kwargs)
		return instance

	@classmethod
	def work(cls, exec_=True, **kwargs):
		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
		from qshot import icons2
		from qshot.entities.work.page import work_page as page
		instance = cls.launch(page.Page, exec_=exec_,
							  icon=icons2.Icon(r'C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/'
											   'icons/icons/clocks/pngaaa.com-329592.png').QIcon,
							  **kwargs)
		return instance

	@classmethod
	def user(cls, **kwargs):
		from qshot.entities.user.page import user_page as page
		return cls.launch(page.Page, **kwargs)

	@classmethod
	def candidate(cls, **kwargs):
		from qshot.entities.candidate.page import candidate_page as page
		return cls.launch(page.Page, **kwargs)

	def currentPage(self):
		return self.page


if __name__=='__main__':
	import time
	tm = time.time()
	EntityWindow.work(sysexit=False)
	EntityWindow.shot(sysexit=False)
	EntityWindow.task(sysexit=False)
	#sEntityWindow.user(sysexit=False)
	EntityWindow.candidate()
	print('BUILD WINDOW', round(time.time()-tm, 3))
