import os, sys, time

import qshot.core
import qshot.config
import qshot.config.environment as qenv
import qshot.core.gui
import qshot.core.application2
import qshot as _qshot
try:
	from qshot.qt import QtGui, QtCore, Qt
except ImportError:
	print('Could not import Qt')
from qshot import Path
from qshot import loggers

if qshot.TYPE_CHECKING:
	from qshot.gui.pages.entity_page import EntityPage

LOG = loggers.getLogger(__name__)



class QshotApp(qshot.core.Application):
	_app_id_2018 = ['Qshot', qshot.__id2__]

	_beta = {
	    'use_view_under_mouse': False
	}
	_preference_defaults = {
		'pref_from_QshotApp': 'booger'
	} # deprecate?

	def __init__(self, appx=None, widget=None, projectname='', errorlogger='',
	             name='', id_2018=None, **gui_args):
		assert name==''
		assert appx is None

		self.gui_args = gui_args
		super(QshotApp, self).__init__(
			appx, widget, projectname,
			errorlogger=errorlogger,
			id_2018=id_2018 # ('qshot-3.0', 'QshotWindow')
		)
		self.window = self.window # type: QshotWindow

	def thumbnail_command(self, operation, entities, callback=None):
		print('old app thumbnail_command()')
		#self.__log.debug(u"EntityPage.cmd_thumbnail_command(operation='%s')" % operation)
		import qshot.thumbnail as thm
		if not entities:
			entities = self.page()._pageSelectedEntities()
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
		print('old app get_entity_type()')
		if not entities:
			raise qshot.exc.ArgumentError('No entities specified')
		typ = [e['entity_type'] for e in entities]
		if len(set(typ)) > 1:
			raise qshot.exc.ArgumentError('More than one entity type in list')
		return typ[0]

	def set_task_value(self, link_type, link_id, step, callback=None, **kwargs):
		## qshot.RAISE_HELL('old app set_task_value()')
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
		# type: () -> EntityPage |
		#qshot.RAISE_HELL('old app page()')
		if self.window:
			return self.window.currentPage()

	def selectedEntities(self, page=None):
		qshot.RAISE_HELL('old app selectedEntities()')
		if not page:
			page = self.window.currentPage()
		return page._pageSelectedEntities()

	def restart(self, exit=True, pyw=True, caller=''):
		print('old app restart()')
		self.window.setCursor(Qt.BusyCursor)
		QtCore.QTimer.singleShot(1000, lambda: self.window.setCursor(Qt.ArrowCursor))
		QtGui.QApplication.processEvents()

		# We MUST ensure prefs are written before launching any new Qshot processes,
		# so call saveWindowSettings directly rather than using signal
		self.window.saveWindowSettings()

		command = '{python} {script}'.format(
			python = qenv.PYTHONW_DEFAULT if pyw else qenv.PYTHON_DEFAULT,
			script = (
				_qshot.PACKAGE_ROOT + "/qshot_main.pyw" if pyw else _qshot.ROOT + "/gui/main.py"
			)
		)
		os.system('start ' + command)
		if exit:
			sys.exit(0)

	def __commands(self): pass
	# Not completely sure if we want this directly on app - we'll see

	def open_dir(self, entities, selected_task_step='', secret=''):
		# Used by Page.cmd_open_dir at least
		if not entities:
			self.show_warning('Nothing selected.')
			return
		if entities[0]['entity_type']=='Version':
			import qshot.filesys.open_dir_2021 as ac
			return ac.open_dir_2021(entities)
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
		       .format(python=qenv.PYTHON2, root=qshot.PACKAGE_ROOT, projectname=project['code']))

		bat = Path().tempfile(suffix='.bat').write(cmd)
		print(bat)
		bat.startfile()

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
		'task_summary_display': {
			'simplified_summary': True,
			'final_overdue_red': False,
			'show_bid_and_worked_in_tooltip': True,
			'always_show_days': True,
			'combine_bid_adjust': True,
			'show_no_task': False,
			'show_id_on_empty_tasks': False,
			'show_assignee_in_narrow_columns': False,
			'show_step_in_narrow_columns': False
		},
		'version_loading': {
			'newest_skip_purged': qshot.DEBUGMODE,
			'newest_skip_rejected': qshot.DEBUGMODE,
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
	            'filter_steps':     None, # deprecate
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
if qshot.config.experimental.MULTI_WINDOW_SUPPORT:
	[
	QshotPreferences._preference_defaults['playPrefs'].pop(k, None)  for k in (
			'filter_steps', 'filter_step_groups'
		)
	]

QshotApp._cls_preferences = QshotPreferences


class EntityWindowApp(QshotApp):
	id_2018 = qshot.__id2__, 'EntityWindowApp'
	name = 'AssetWindow'
EntityWindowApp._cls_preferences = QshotPreferences

class EntityWindow(QtGui.QDialog):
	def __init__(self, parent, pageClass, conditions=None, projectname='kardemommeby',
				 hideOnClose=False, parentApp=None, **kwargs):
		super(EntityWindow, self).__init__(parent)
		self.resize(kwargs.pop('width', 1280), kwargs.pop('height', 800))

		self._tm = time.time()
		self.app18 = qshot.connect_app2018(self, EntityWindowApp(), 'EntityWindow')
		self.app18.window = parentApp.window if parentApp else None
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
	def launch(cls, pageClass, exec_=True, icon=None, windowTitle='', dark=True, **kwargs):
		LOG.debug('EntityWindow.launch %s' % pageClass.page_type)
		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
		qshot._RUNNING_QLOAD_FILTHY_MAP_ENTITY_HACK = True # auto map entity
		try:
			from qshot.qt.launch import launch
		except ImportError:
			from qshot.qt.window import launch

		instance = launch(cls, dark=dark, pageClass=pageClass,
						  exec_=False, **kwargs)
		if kwargs.get('QCLOCK_OVERRIDE_APP'):
			return instance
		if icon:
			instance.setWindowIcon(icon)
		else:
			from qshot import icons2
			instance.setWindowIcon(icons2.film.clapper_green.QIcon)
		instance.setWindowTitle(windowTitle or instance.page.page_type)

		if qshot._DEBUG.debug_hotkeys:
			from qshot.lib.qdebug import widgets
			widgets.make_debug_hotkeys(instance)

		if exec_:
			from qshot.qt import set_windows_app_id
			set_windows_app_id('EntityWindow')
			qapp.exec_()
		LOG.debug('EntityWindow.launch %s done' % pageClass.page_type)
		return instance

	@classmethod
	def project(cls, **kwargs):
		from qshot.entities.project.page import project_page as page
		return cls.launch(page.Page, **kwargs)

	@classmethod
	def asset(cls, **kwargs):
		from qshot.entities.asset.page import asset_page as page
		return cls.launch(page.Page, **kwargs)


	@classmethod
	def myspace(cls, **kwargs):
		from qshot.apps.myspace.gui import myspace_page as page
		return cls.launch(page.Page, **kwargs)

	@classmethod
	def shot(cls, **kwargs):
		from qshot.entities.shot.page import shot_page as page
		return cls.launch(page.Page, **kwargs)

	@classmethod
	def playlist(cls, **kwargs):
		from qshot.entities.playlist.page import playlist_page as page
		return cls.launch(page.Page, **kwargs)

	@classmethod
	def slate(cls, **kwargs):
		from qshot.entities.slate.page import slate_page as page
		return cls.launch(page.Page, **kwargs)

	@classmethod
	def version(cls, **kwargs):
		from qshot.entities.version.page import version_page as page
		return cls.launch(page.Page, **kwargs)

	@classmethod
	def task(cls, exec_=True, **kwargs):
		from qshot.entities.task.page import task_page as page
		instance = cls.launch(page.Page, exec_=exec_, **kwargs)
		return instance

	@classmethod
	def project_overview(cls, exec_=True, **kwargs):
		from qshot.entities.project.page.overview2 import Page
		instance = cls.launch(Page, exec_=exec_, **kwargs)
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
	def user(cls, **kwargs):
		from qshot.entities.user.page import user_page as page
		return cls.launch(page.Page, **kwargs)

	@classmethod
	def candidate(cls, **kwargs):
		from qshot.entities.candidate.page import candidate_page as page
		return cls.launch(page.Page, **kwargs)

	def currentPage(self):
		return self.page
"""
def demoApp(name):
	from qshot.core import DemoApplication
	class App(DemoApplication):
		id_2018 = (qshot.__id2__, name)
		#project = {'code': 'kardemommeby', 'id': 1008}
		_gui_settings = {
			#'multi_select': True,
			#'sidebar_show_debug_buttons': qshot.DEBUGMODE,
			#'sidebar_show_workspace_combo': False
		}
		global_config = {}

	return App(
		parent_app=None,
		parent_widget=None,
		project='',
		errorlogger='',
		registry=None,
		save_settings_on_close=False,
		overrides=None,
		id_2018=None,
		save_prefs_to_db=False,
	)
"""

if __name__=='__main__':
	import time
	tm = time.time()
	EntityWindow.task(sysexit=False)
	EntityWindow.shot(sysexit=False)
	#sEntityWindow.user(sysexit=False)
	EntityWindow.candidate()
	print('BUILD WINDOW', round(time.time()-tm, 3))
