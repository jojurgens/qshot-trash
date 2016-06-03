import os, time
from qshot.qt import Qt, QtCore, QtGui
from qshot.lib.qpath import Path
import qshot.gui.pages.entity_page
import qshot.lib.qpath.pathstr as pathstr
from qshot.config import default_projects
import qshot.entities.project.page.project_columns  as project_columns
import qshot.entities.project.page.project_cell     as project_cell
import qshot.entities.project.page.project_menu     as project_menu
import qshot.entities.project.page.project_details  as project_details

from qshot.loggers import register_logger
_LOGNAME = 'qshot.entities.project.page.project_page'
_debug = register_logger(_LOGNAME).debug

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Project'
	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': project_menu.ViewContextMenu,
	        'GridContextMenuX_module': project_menu
	    },
	    'config': {
	        'auto_load': True,
	        'has_sidebar': True,
	        'has_details': True,
	        'has_subtabs': True,
	        'viewLayout_card': True,
	        'gridConfig': {
	            'cardWidth': 300
	        }
	    }
	}
	__log = register_logger(_LOGNAME + '.Page')

	def __init__(self, *args, **kwargs):
		self.__log.debug('')
		self.___BUILT = False
		super(Page, self).__init__(*args, **kwargs)

	def _afterBuild(self): # signal?
		#super(Page, self).build()
		self.__log.debug('')
		if self.___BUILT:
			print 'project.Page.build() called twice'
		self.___BUILT = True

		self.GUI.page_layout.set_sidebar_width(220)

##		# inject the toolbar. Have to do this after the ui file has loaded
##		toolbar_placeholder = self.GUI.page_layout.gui.toolbar_placeholder
##		layout = toolbar_placeholder.layout()
##		toolbar_placeholder.hide()
##		self.GUI.page_layout.gui.verticalLayout_4.insertWidget(1, self.toolBar)

		if self.toolBar:
			self.toolBar.sig_project_toolbar_play.connect(self.cmd_play)
			self.toolBar.sig_project_toolbar_opendir.connect(self.cmd_open_folder)

		#self._add_subtabs()
		try:
			self.GUI.page_layout.pagelayout_filters_changed.connect(
			    lambda flt: self.load(filters=flt, caller='build>pagelayout_filters_changed'))
		except Exception as err:
			print 'ERROR', err

##		doc = '''Searches for given text in Name, Product/Client, Agency,
##Description, Tags, Director, Art Director - and path to Root, Online, and Movie.
##
##Press Q to jump to the search field from anywhere else on the page.
##Press Esc to clear the search field.
##'''
##		print 'SKIP setToolTip flt_search_text'
##		self.GUI.page_layout.search_lineedit_UGLY.setToolTip(doc)
		self.GUI.page_layout.sidebar_widget.search_lineedit_UGLY.setStatusTip('Search by text')



##	def _build_pagelayout(self):
##		self.__log.debug('')
##		from qshot.entities.project.page.project_page_layout import PageLayout
##		self.GUI.page_layout = PageLayout(self.widget, self._widget_name)


##	def _set_toolbar(self, width=None, height=None):
##		self.__log.debug('')
##		steps = qshot.config_tasks.get_steps('Shot', self.projectname)
##		tb = project_toolbar.Toolbar(self.widget, self,
##		                             APP_ID = self._app_id,
##		                             DADDY_DEPRECATE = self,
##		                             view_controller = self.CONTROLLER) # todo: self.classes
##		return tb

##	def build(self):
##		# run normal build method, then parent page specific widget
##		super(Page, self).build()
##		#view_owner_layout = self.GUI.page_layout._layout_left # NO, need one above, after kakakak
##		self.GUI.page_layout.kakkakak.insertWidget(0, self.toolbar_filters)
##		#self.GUI.page_layout.kakkakak.addWidget(self.toolbar_filters)
##
##	def _set_toolbar(self):#, width=None, height=None):
##		# ad the standard grid toolbar
##		self.toolbar = super(Page, self)._set_toolbar()
##
##		# add the filters toolbar
##		# this is added to the layout *after* self.GUI.page_layout has been built
##		import qshot.entities.project.page.project_toolbar as project_toolbar
##		self.toolbar_filters = project_toolbar.FilterToolbar(self.widget)



	def _on_show_contextmenu(self, menu):
		super(Page, self)._on_show_contextmenu(menu)
		import qshot.entities.project.page.project_menu as HAHAHAH
		HAHAHAH._on_show_contextmenu(self, menu)

	def _afterSelectionChanged_DATA(self, view, rows,
	                                thisSuckerIsCalledByDetailsTab=False):
		# Rerouted from entity_page_SCRATCH._after_grid_selection_changed_DATA()
		# We do that so we can set breakpoints in one place to track all sub page loading
		if not self.details:
			# bah, crappy code - can do better:
			details = self.sidePanel.tabs['Fuxk UO']
			if isinstance(details, project_details.Details):
				self.details = details
			else:
				return
		if rows:
			self.details.load([x.sourcedata for x in rows])
			self.widget.signal_go_to_project.emit(rows[0].sourcedata, False)
		else:
			self.details.clear()

	def _startfile(self, what):
		self.__log.debug(what)
		rows = self.view2().getSelected()
		if len(rows)>20:
			sdafad21sd = ('files','movies')[what=='movie']
			QtGui.QMessageBox.warning(self.GUI.page_layout.gui.tabWidget_2, u'Warning',
			    'Opening %i %s may not be such a great idea.' % (len(rows), sdafad21sd),
			    QtGui.QMessageBox.Ok)
			return

		for row in rows:
			path = row.sourcedata['path_root']
			if what=='path_movie':
				path = row.sourcedata['path_movie']
			if path:
				os.startfile(path)


	def _cmd_open_thing(self, what):
		self.__log.debug(what)
		entities = self.get_selected_entities()

		def thing_exists(thing):
			if not Path(thing).exists():
				self.show_error(("Could not find %s\n"
					             "It may have been moved, or you don't have access to the server it's on")% thing,
					            '%s not found'%what.capitalize())
				return False
			return True

		if len(entities)>20:
			sdafad21sd = ('files','movies')[what=='movie']
			QtGui.QMessageBox.warning(self.GUI.page_layout.gui.tabWidget_2, u'Warning',
			    'Opening %i %s may not be such a great idea.' % (len(rows), sdafad21sd),
			    QtGui.QMessageBox.Ok)
			return

		if len(entities)==0:
			QtGui.QMessageBox.warning(self.widget,
			                          'Error', 'Nothing selected',
			                          QtGui.QMessageBox.Ok)
			return

		for entity in entities:
			thing = Path([entity['path_root'], entity['path_movie']][what=='movie'])
			if not thing:
				self.show_error('No %s has been registered for this project'%what, 'Error')

			if what=='movie' and '#' in thing or thing.endswith('.rv'):
				if '#' not in thing:
					if thing_exists(thing):
						return self.cmd_play_rv(thing)
				else:
					# imseq path with #, so just check for existence of parentdir
					if thing_exists(thing.parent):
						return self.cmd_play_rv(thing)

			elif what=='movie':
				play_vlc = self.toolBar.checkBox_vlc.isChecked()
				play_fullscreen = ('', ' --fullscreen')[self.toolBar.checkBox_fullscreen.isChecked()]
				if not thing_exists(thing):
					return
				if play_vlc:
					for vlc in (r"C:\Program Files (x86)\VideoLAN\VLC\vlc.exe",
						    r"S:\pipeline\programfiles\video\VideoLAN\vlc.exe"):
						if os.path.exists(vlc):
							cmd = '"%s" "%s" --loop%s' % (vlc, thing.str.replace('/','\\'), play_fullscreen)
							bat = Path().tempfile('qshot_vlc', '.bat').write(cmd)
							import subprocess
							process = subprocess.Popen(bat)
							print cmd
							#prinxt process.communicate()
							#bat.remove()
							break
			elif thing_exists(thing):
				Path(thing).startfile()

	def cmd_play_rv(self, thing):
		self.__log.debug('')
		import qconfig.environment as qenv
		import subprocess
		rv = qenv.get_rv(local_first=True)
		process = subprocess.Popen('{rv} "{thing}"'.format(**locals()))


	def cmd_play(self, *x):
		self.__log.debug('')
		self.widget.setCursor(Qt.BusyCursor)
		QtCore.QTimer.singleShot(500, lambda: self.widget.setCursor(Qt.ArrowCursor))
##		WIDGET = self.widget
##		class RestoreCursor(QtCore.QThread):
##			def run(self):
##				time.sleep(0.5)
##				WIDGET.setCursor(Qt.ArrowCursor)
##		self._restore_cursor_thread = RestoreCursor(self.widget)
##		self._restore_cursor_thread.run()

		self._cmd_open_thing('movie')
		self.widget.setCursor(Qt.ArrowCursor)



	def cmd_open_folder(self):
		self.__log.debug('')
		self._cmd_open_thing('root folder')

	def get_info(self):
		try:
			def total_size_count(slected):
				totalsize, totalsize_all   = 0, True
				totalcount, totalcount_all = 0, True

				for x in slected:
					if x['size']:
						totalsize += x['size']
					else:
						totalsize_all = False
					if x['file_count']:
						totalcount += x['file_count']
					else:
						totalcount_all = False
				return totalsize, totalsize_all, totalcount, totalcount_all

			def sizeof_fmt(num):
				#num = num / 1024.0 / 1024.0
				#num = num * 1024
				for x in [' mb',' gb',' tb']:
					if num < 1024.0:
						return "%3.1f %s" % (num, x)
					num /= 1024.0

			if not self.ENTITY_LIST2:
				return ''
			count_all = len(self.ENTITY_LIST2)
			slected = self.get_selected_entities()
			count_selected = len(slected)

			if count_selected and count_all!=count_selected:
				text = '%i/%s projects' % (count_selected, count_all)
				totalsize, totalsize_all, totalcount, totalcount_all = total_size_count(slected)

			elif self.ENTITY_LIST2:
				text = '%i projects%s' % (count_all, ('','s')[count_all>1])
				totalsize, totalsize_all, totalcount, totalcount_all = total_size_count(self.ENTITY_LIST2)
			else:
				text = ''
			if totalcount:
				totalcount = pretty_number(totalcount)

			if count_all and totalsize == 0:
				pass#text += ' - 0 kb'
			elif totalsize:
				if not totalcount_all:
					at_least = 'at least '
				else:
					at_least = ''
				text += ' - %s%s / %s files' % (at_least, sizeof_fmt(totalsize), totalcount)
			return text
		except Exception as err:
			return 'ERROR 39301'


def pretty_number(n):
	"""Converts a number to a nicely formatted string.
	   Example: 6874 => '6,874'."""
	l = []
	for i, c in enumerate(str(n)[::-1]):
		if i%3==0 and i!=0:
			l += ','
		l += c
	return "".join(l[::-1])


##		entities = self.grid.get_selected_entities2()
##		movie = entities[0]['path_movie']
##		if not movie:
##			self.show_error('No movie has been registered for this project', 'Error')
##		movie = Path(movie)
##		if not Path(movie).exists():
##			self.show_error(("Could not find movie. It may have been moved,\n"
##			                "or you don't have access to the server it's on"),
##			                'Movie not found')
##		else:
##			movie.startfile()



##	def initSlots(self):
##		raise Exception('dont call this')




##	def load(self, *args, **kwargs):
##		return self.GRID.load(*args, **kwargs)

	def _on_grid_selection_changed(self, view, rows):
		super(Page, self)._on_grid_selection_changed(view, rows)
		if rows:
			self.__log.debug('emit signal_go_to_project')
			self.widget.signal_go_to_project.emit(rows[0]['sourcedata'], False)


class ProjectWindow(QtGui.QMainWindow):
	_sig_rcv_show_info_popup = QtCore.pyqtSignal(list, int)
	_sig_rcv_hide_info_popup = QtCore.pyqtSignal()
	def __init__(self, parent):
		self._tm = time.time()
		super(ProjectWindow, self).__init__(parent)
		from qshot.gui.main_config import GuiConfig
		self.config_global = Config(self)
		self.config_global.mainwindow_instance = self

		self.page = Page(self,
		                 app_id = ('qScripts', 'qShot_2.4'),
		                 project = default_projects['no_project'],
		                 projectname = default_projects['no_project']['code'],
		                 config_global = self.config_global)
		self.setCentralWidget(self.page.widget)
		self.page.build()

	def showEvent(self, event):
		super(ProjectWindow, self).showEvent(event)
		print 'SHOW WINDOW', round(time.time()-self._tm, 3)
		self.page.loadManager.megaLoad(load_secret='sdaoisdoao')

	@classmethod
	def launch(cls, *args, **kwargs):
		import qshot.qt.launch
		import qshot.startup
		#qshot.startup._save_session_info()
		qshot.qt.launch.launch(cls, dark=True, *args, **kwargs)

if __name__=='__main__':
	import time
	tm = time.time()
	ProjectWindow.launch(parent=None)
##	from qshot.gui.main_config import Config
##	#qapp = QtGui.QApplication([])
##	class ProjectWindow(QtGui.QMainWindow):
##		_sig_rcv_show_info_popup = QtCore.pyqtSignal(list, int)
##		_sig_rcv_hide_info_popup = QtCore.pyqtSignal()
##	window = ProjectWindow(None)
##	config = Config(window)
##	window.config_global = config
##	print config
##	page = Page(window,
##	            app_id = ('qScripts', 'qShot_2.4'),
##	            project = {'code': 'HACK SHIT', 'config': {}},
##	            projectname = 'HACK SHIT',
##	            config_global = config)
##	window.setCentralWidget(page.widget)
##	page.build()
##	window.show()
	print 'BUILD WINDOW', round(time.time()-tm, 3)
	qapp.exec_()
