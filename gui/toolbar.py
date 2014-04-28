import sys, time
from qshot.qt import QtCore, QtGui
Qt = QtCore.Qt

import qshot.config_tasks
import qshot.config as CONFIG
import qshot.loggers
import qshot.qt.icons as qicons
import qshot.qt.qthelpers as qth
#import qshot.gui.menus
import qshot.gui.menus2 as menus2
from qshot.gui.widgets import ArtistCombo, ProjectCombo,\
     EntityCombo, StepCombo, SequenceComboLayout

from qshot.gui.menus2 import FolderMenu, PlaybackOptionsMenu
from qshot.gui.widgets import RotatedLabel
import qshot.config as CONFIG

"""
	def __init__(self,
	             parent,
	             owner = None,
	             etype='',
	             steps=None,
	             projectname='',
	             width=None,
	             height = [27,66][TITLE],
	             horizontal = True,
	             background_color = '',
	             app_id=None): #self.centralwidget
		super(EntityToolBar, self).__init__(parent)
		self.__debug('')

		self.owner = owner
		self._app_id = app_id
		self.steps = steps
		self.things = {}
		self.projectname = projectname
		self.entity_type = etype # TODO: toolbar entity_type only needed by MiscToolbar

		height = height or 16777215
		width = width or 16777215
		self.setMaximumSize(QtCore.QSize(width, height))

		self.setFrameShape(QtGui.QFrame.NoFrame)
		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setWidgetResizable(True)
		self.setContentsMargins(0,0,0,0) # left top right bottom

		self.setupUi(height, width, horizontal)

		self.add_items()
		self._set_focusPolicy()


	def setupUi(self, height, width, horizontal, background_color=''):
		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, width, height+5))
		self.scrollAreaWidgetContents.setMaximumSize(QtCore.QSize(width, height+15))
		self.setWidget(self.scrollAreaWidgetContents)

		if TITLE:
			penis = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
			self.add_spacer(penis, 1, 1, True)
			label = QtGui.QLabel('<font size=4><b>pelle2 Shots</b>')
			penis.addWidget(label)
			self.add_spacer(penis, 1, 1, True)
			penis.setMargin(0)
			penis.setSpacing(0)


			#if horizontal:
			self.layout = QtGui.QHBoxLayout(self.scrollAreaWidgetContents)
			penis.addLayout(self.layout)
		else:
			self.layout = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)

		#self.frame.setLayout(self.layout)
		self.layout.setMargin(0)
		self.layout.setSpacing(0)
"""
ICONS = "../../../../gui/resources/icons/"

class EntityToolBar(QtGui.QScrollArea):
	button_size = (30,30)
	play = QtCore.pyqtSignal()
	play_selected = QtCore.pyqtSignal()
	export = QtCore.pyqtSignal()
	step_selected = QtCore.pyqtSignal(str)
	show_panel = QtCore.pyqtSignal(str)


	__logname = 'qgui.toolbars.EntityToolBar'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	#	        image: url(file:///C:/Users/joju/Documents/_SYNC/qscripts_jj2/qscripts/packages/gui/resources/icons/arrow/thin_right_12.png);

	button_stylesheet = '''
	    QPushButton:pressed {
	        background-color: #3c3c3c;
	    }
	    QPushButton::menu-indicator {
	        image: url(:ice.png);
	        subcontrol-origin: padding;
	        subcontrol-position: right bottom;
	        left: 6px;
	    }
	    QPushButton::menu-indicator:pressed, QPushButton::menu-indicator:open {
	        position: relative;
	        top: 12px; left: 12px; /* shift the arrow by 2 px */
	    }
	'''

	def __init__(self,
	             parent,
	             owner = None,
	             etype='',
	             steps=None,
	             projectname='',
	             width=None,
	             height = 27,
	             horizontal = True,
	             background_color = '',
	             app_id=None): #self.centralwidget
		super(EntityToolBar, self).__init__(parent)
		self.__debug('')

		self.owner = owner
		self._app_id = app_id
		self.steps = steps
		self.things = {}
		self.projectname = projectname
		self.entity_type = etype # TODO: toolbar entity_type only needed by MiscToolbar

		height = height or 16777215
		width = width or 16777215
		self.setMaximumSize(QtCore.QSize(width, height))

		self.setFrameShape(QtGui.QFrame.NoFrame)
		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setWidgetResizable(True)
		self.setContentsMargins(0,0,0,0) # left top right bottom

		self.setupUi(height, width, horizontal)

		self.add_items()
		self._set_focusPolicy()


	def setupUi(self, height, width, horizontal, background_color=''):
		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, width, height+5))
		self.scrollAreaWidgetContents.setMaximumSize(QtCore.QSize(width, height+15))
		self.setWidget(self.scrollAreaWidgetContents)

##		self.frame = QtGui.QFrame(self.scrollAreaWidgetContents)
##		self.frame.setMaximumSize(QtCore.QSize(width, height+15))
##
##		if background_color:
##			self.frame.setStyleSheet('''
##				QFrame {
##					 background-color: red;
##				 }
##				QPushButton:pressed {
##					 background-color: #3c3c3c;
##				 }''')
####		self.frame.setFrameShape(QtGui.QFrame.Raised)
####		self.frame.setFrameShadow(QtGui.QFrame.Raised)

		if horizontal:
			self.layout = QtGui.QHBoxLayout(self.scrollAreaWidgetContents)
		else:
			self.layout = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)

		#self.frame.setLayout(self.layout)
		self.layout.setMargin(0)
		self.layout.setSpacing(0)

		if CONFIG.debug['show_layout_labels']:
			self.layout.addWidget(QtGui.QLabel('EntityToolbar.layout'))


	def _set_focusPolicy(self, policy=Qt.NoFocus):
		for thing in vars(self).values():
			if isinstance(thing, QtGui.QPushButton):
				try:
					thing.setFocusPolicy(policy)
				except:
					pass

	def add_items(self):
		raise Exception('Must be implemented by child class')

	def add_spacer(self, parent, width, height, expanding):
		sizePolicy = (QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding)[expanding]
		spacer = QtGui.QSpacerItem(width, height, sizePolicy)
		parent.addItem(spacer)
		return spacer

	def add_thumbslider(self, parent=None):
		parent = parent or self.layout

		self.thumbSlider = QtGui.QSlider(self.scrollAreaWidgetContents)
		self.thumbSlider.setMaximumSize(QtCore.QSize(100, 15))
		self.thumbSlider.setMinimumSize(QtCore.QSize(50, 15))
		self.thumbSlider.setMinimum(85)
		self.thumbSlider.setMaximum(720)
		self.thumbSlider.setPageStep(1)
		self.thumbSlider.setValue(200)
		self.thumbSlider.setOrientation(QtCore.Qt.Horizontal)
		parent.addWidget(self.thumbSlider)

##	def setup_maya_button(self, owner, layout):
##		import qshot.programs.maya.menus2 as maya_menus#import MayaCommandsMenu
##		reload(maya_menus)
##
##		self.maya_scenes_button = \
##		    self.make_iconbutton(owner, layout, '',
##		                         qicons.filetypes.ma,
##		                         None,
##		                         tooltip = 'Open Maya Scenes',
##		                         flat = True)
##
##		self.maya_commands_button = \
##		    self.make_iconbutton(owner, layout, '',
##		                         qicons.maya_logo,
##		                         None,
##		                         tooltip = 'Maya Commands',
##		                         flat = True)
##
##		if 'maya' not in sys.executable and not 'jj' in __file__:
##			self.maya_commands_button.hide()
##
##		self.maya_commands_menu = maya_menus.MayaCommandsMenu(self)
##		self.maya_commands_button.setMenu(self.maya_commands_menu)
##
##		self.maya_scenes_menu = maya_menus.MayaScenesMenu(self)
##		self.maya_scenes_button.setMenu(self.maya_scenes_menu)


	def make_iconbutton(self, *args, **kwargs):
		kwargs['width'] = kwargs.get('width') or self.button_size[0]
		kwargs['height'] = kwargs.get('height') or self.button_size[1]
		return make_iconbutton(*args, **kwargs)


	def get_selected_rows(self):
		return self.DADDY.view().getSelected()


	def toggle_visibility(self, what, on_off):
		what = str(what)
		if what not in self.things:
			return  # fx vfx
		for name, thing in self.things[what].items():
			if 'artist' in name and not thing.ARTISTS:
				thing.setVisible(False)
			else:
				thing.setVisible(on_off)


	def setEnabled(self, on_off):
		for step, things in self.things.items():
			for thing in things.values():
				thing.setEnabled(on_off)
		if hasattr(self, 'seqCombo'):
			self.seqCombo.setEnabled(on_off)


##class SequenceToolbar(EntityToolBar):
##	__debug = qshot.loggers.register_logger('qgui.toolbars.Seq').debug
##	def add_items(self):
##		self.__debug('')
##		self.playSelectedButton = None#self.add_play_selected_button(None, self.layout)
##		self.exportButton = None# = self.add_export_button(None, self.layout)
##		self.add_spacer(self.layout, 1,1, True)
##		#self.playSelectedButton.hide()
##		#self.exportButton.hide()
##
##		if self.projectname=='pelle2':
##			from qshot.lib.qpath import Path
##			last_synced = Path(CONFIG.cachedir, 'pelle2_sequences_googledoc.csv')
##			if not last_synced.exists():
##				# jj hack at home
##				last_synced = Path(r'C:\Users\joju\Documents\_SYNC\qscripts_jj2\db\pelle2_sequences_googledoc.csv')
##
##			last_synced = last_synced.modified().format('%A, %d %B, %Y - %H:%M')
##			self.layout.addWidget(
##			    QtGui.QLabel('Last synced %s  ' % last_synced))
##			def goog(*x):
##				import webbrowser
##				webbrowser.open_new_tab('https://docs.google.com/a/qvisten.no/spreadsheet/ccc?key=0As8BgXO8xhaEdC11SlRrT09Id2NLQUxMbDJwa2RSM3c&pli=1#gid=0')
##			self.googleButton = self.make_iconbutton(
##			    None, self.layout, 'Open Google Document',
##			    qicons.logos.google_spreadsheet,
##			    goog, width=155)


##class MiscToolbar(EntityToolBar):
##	__debug = qshot.loggers.register_logger('qgui.toolbars.Seq').debug
##
##	shotgun_sync = QtCore.pyqtSignal()
##	refresh_page = QtCore.pyqtSignal(bool)
##	show_create_entity_dialog = QtCore.pyqtSignal()
##
##	def add_items(self):
##		self.__debug('')
##
##		self.button_create_entity = QtGui.QPushButton('Create %s '%self.entity_type)
##		self.button_create_entity.setIcon(qicons.actions.new.getQIcon())
##		self.field_show_active = QtGui.QCheckBox('Show Active Only')
##
##		self.layout.addWidget(self.button_create_entity)
##		self.add_spacer(self.layout, 10,1, False)
##		self.layout.addWidget(self.field_show_active)
##		self.add_spacer(self.layout, 1, 1, True)
##
##		self.shotgun_sync_button = \
##		    self.make_iconbutton(None,
##		                         self.layout, 'Sync with Shotgun  ',
##		                         qicons.shotgun_logo,
##		                         tooltip = 'Fetch latest user data from Shotgun')
##
##		#self.add_spacer(self.layout, 1, 10, False)
##
##		self.shotgun_open_button = \
##		    self.make_iconbutton(None,
##		                         self.layout, 'Open %s page in Shotgun' % self.entity_type,
##		                         qicons.shotgun_logo,
##		                         tooltip = 'Open Shotgun page. New entities must be added in Shotgun, then synced to qShot')
##
##		def pung(*x):
##			self.refresh_page.emit(*x)
##
##		self.button_create_entity.clicked.connect(self.show_create_entity_dialog)
##		self.field_show_active.clicked.connect(lambda *x: self.refresh_page.emit(*x))
##		self.shotgun_sync_button.clicked.connect(lambda *x: self.shotgun_sync.emit())
##		self.shotgun_open_button.clicked.connect(self.open_page)
##		#self.add_spacer(self.layout, 1, 1, True)
##
##	def open_page(self, *x):
##		from shotgun_urls import urls
##		import webbrowser
##		entity_type = self.entity_type=='User' and 'HumanUser' or self.entity_type
##		webbrowser.open_new_tab(urls['main'][entity_type])



##class SolanShotBottomBar(EntityToolBar):
##	__debug = qshot.loggers.register_logger('qgui.toolbars.SolanShotBottomBar').debug
##	def add_items(self):
##		self.scrollAreaWidgetContents.setStyleSheet('color: rgb(0,1,111)')
##		self.setMaximumSize(QtCore.QSize(16777215, 20))
##		self.__debug('')
##		self.add_thumbslider()
##		self.add_spacer(self.layout, 1,1, True)



##class TaskFilters(QtGui.QFrame):
##	__debug = qshot.loggers.register_logger('qgui.toolbars.TaskFilters').debug
##	__signal = qshot.loggers.register_logger('qgui.toolbars.TaskFilters.signals').debug
##	cleared = QtCore.pyqtSignal()
##
##	def __init__(self, parent, steps, app_id, projectname='', lazy=False):
##		self.__debug('')
##		super(TaskFilters, self).__init__(parent)
##		self.steps, self._app_id, self.projectname =\
##		    steps, app_id, projectname
##		self.things = {}
##
##		if not self.steps:\
##		   self.steps = self.get_steps()
##
##		self.qsettings = QtCore.QSettings(*self._app_id)
##		self.qsettings.beginGroup('solan_shot_toolbar')
##		self.settings = self.get_settings()
##
##		self.hlayout = QtGui.QHBoxLayout(self)
##		self.hlayout.setMargin(0)
##
##		if not lazy:
##			self.build(self.steps)
##
##	def get_steps(self):
##		return qshot.config_tasks.get_steps('Shot', self.projectname)
##
##	def get_step_artists(self, step):
##		return qshot.config_tasks.get_artists('Shot', self.projectname, step)
##
##	def build(self, steps):
##		self.__debug('')
##		for step in steps:
##			self.add_things(step)
##
##		self.add_spacer(self.hlayout, 10, 1, False)
##		self._add_comments_lineedit()
##
##		self.comments_editorial = QtGui.QCheckBox('Editorial')
##		self.hlayout.addWidget(self.comments_editorial)
##		self.comments_editorial.setVisible(self.settings['comments_editorial'])
##
##		self._add_toolbar_config_button()
##
##
##	def clear(self, blockSignals=False):
##		self.__debug('')
##		for thing in self.things.values():
##			for widget in thing.values():
##				if not isinstance(widget, QtGui.QLabel):
##					try:
##						qth.setValue(widget, '', blockSignals=True)
##					except:
##						print 'Failed to clear %s' % widget
##
##		qth.setValue(self.comments, '')
##		self.cleared.emit()
##
##		if not blockSignals:
##			self.__signal('emit cleared')
##			self.cleared.emit()
##
##
##	def add_things(self, step):
##		self.things[step] = {}
##		label = self.things[step]['label'] = QtGui.QLabel('%s: '%step.capitalize())
##		self.hlayout.addWidget(label)
##
##		# task assignee combo
##		self._add_artist_combo(step)
##
##		self.things[step]['spacer1'] = QtGui.QLabel(' ')
##		self.hlayout.addWidget(self.things[step]['spacer1'])
##
##		self._add_status_combo(step)
##		self.things[step]['spacer2'] = QtGui.QLabel(' ')
##		self.hlayout.addWidget(self.things[step]['spacer2'])
##
##		visible = self.settings.get(step, True)
##		for widget in self.things[step].values():
##			widget.setVisible(visible)
##		if not self.things[step]['artist_combo'].ARTISTS:
##			self.things[step]['spacer1'].hide()
##			self.things[step]['artist_combo'].hide()
##
##
##	def _add_comments_lineedit(self):
##		self.comments = _LineEdit()
##		self.comments.setPlaceholderText('Comments')
##		self.hlayout.addWidget(self.comments)
##
##
##	def _add_elements_combo(self):
##		self.elements_label = QtGui.QLabel('MattePaint: ')
##		self.elements = EntityCombo()
##		self.elements.setMinimumWidth(70)
##		self.elements.setMaximumWidth(180)
##		self.elements.view().setMinimumWidth(300)
##		self.elements.view().setMinimumHeight(400)
##		self.hlayout.addWidget(self.elements_label)
##		self.hlayout.addWidget(self.elements)
##
##
##	def _add_status_combo(self, step):
##		combo = StatusCombo(self, 'Shot', self.projectname, step)
##		self.things[step]['status_combo'] = combo
##		self.hlayout.addWidget(combo)
##
##
####	def get_artists(self, step):
####		if self.projectname=='solan':
####			return CONFIG.page_defaults.tasks.solan.assignees[step]
####		elif self.projectname=='pelle2':
####			return CONFIG.page_defaults.tasks.pelle2.assignees[step]
####		else:
####			raise NotImplementedError('other projects')
##
##
##	def _add_artist_combo(self, step):
##		#artists = qs.page_defaults.tasks.solan.assignees
##		artists = [('','')]
##		#if step=='vfx':
##		#	step = 'fx'
##		step_artists = self.get_step_artists(step)
##		for artist in self.get_step_artists(step):
##			artists.append((artist.split(' ')[0], artist))
##
##		artist_combo = self.things[step]['artist_combo'] = \
##		    ArtistCombo(self, artists)
##		artist_combo.ARTISTS = step_artists
##
##		artist_combo.setMaximumWidth(75)
##		self.hlayout.addWidget(artist_combo)
##
##
##
##	def _add_toolbar_config_button(self):
##		self.config_button = make_iconbutton(
##		    None, self.hlayout, '', qicons.actions.config_wrench,
##		    width=25, tooltip='Configure toolbar')
##
##		#class TaskCombosVisibility(QtGui.QMenu):
##		#	def __init__(self, parent, settings, steps, callbacks):
##		#		QtGui.QMenu.__init__(self, parent)
##		menu = QtGui.QMenu(self)
##		menu.setTearOffEnabled(True)
##
##		qth.makeAction(menu, 'Clear All', lambda x: self.clear())
##		menu.addSeparator()
##
##		for step in self.steps:
##			stepname = getattr(CONFIG.steps, step)
##			action = qth.makeAction(menu, 'Show '+stepname[1],
##	                       lambda x, step=stepname[0]: self.toggle_visibility(step),
##	                       # qicons.tasks.cleanup_12,
##	                       checkable=True, checked=self.settings[stepname[0]])
##
##		action = qth.makeAction(menu, 'Show Editorial Comments',
##	                   lambda x, step=stepname[0]: self.toggle_visibility('comments_editorial'),
##	                   # qicons.tasks.cleanup_12,
##	                   checkable=True, checked=self.settings['comments_editorial'])
##
##
##		self.config_menu = menu
##		self.config_button.setMenu(menu)
##
##
##	def add_spacer(self, parent, width, height, expanding):
##		sizePolicy = (QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding)[expanding]
##		spacer = QtGui.QSpacerItem(width, height, sizePolicy)
##		parent.addItem(spacer)
##		return spacer
##
##
##	def toggle_visibility(self, what):
##		on_off = not self.settings[what]
##		self.settings[what] = on_off
##		self.qsettings.setValue(what, on_off)
##		print 'toggle_visibility', what, on_off
##
##		if what=='comments_editorial':
##			self.comments_editorial.setVisible(on_off)
##			return
##
##		for widget in self.things[what].values():
##			widget.setVisible(on_off)
##		artists = self.things[what]['artist_combo'].values
##		if not artists or artists==[('','')]:
##			self.things[what]['artist_combo'].hide()
##
##
##	def get_settings(self):
##		print 'DISABLED: toolbar.get_settings'
##		return
##		qt2py = variant_to_pyobject
##		qsettings = self.qsettings
##
##		defaults = {'light':True, 'render':True, 'comp':True, 'clean':True}
##
##		settings = {}
##		for step in self.steps:
##			settings[step] = qt2py(qsettings.value(step, defaults.get(step, False)))
##		settings['comments_editorial'] = qt2py(qsettings.value('comments_editorial', False))
####			'clean': qt2py(qsettings.value('clean', True)),
####			'fx':     qt2py(qsettings.value('vfx', True)),
####			'vfx':     qt2py(qsettings.value('vfx', True)),
####			'comp':    qt2py(qsettings.value('comp', True))
####		}
##		return settings



class ShotToolbar(EntityToolBar):
	set_playback_option = QtCore.pyqtSignal(str, str)
	sequence_selected = QtCore.pyqtSignal(str)
	filters_changed = QtCore.pyqtSignal()
	#no_sequence_selected = QtCore.pyqtSignal(str)

	__logname = 'qgui.toolbars.ShotToolbar'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	steps = ('anim','light','render','vfx','comp')

	def add_items(self):
		self.__debug('')

		self.add_sequence_combo(None, self.layout)
		self.add_spacer(self.layout, 10, 1, False)
		self.add_step_combo(None, self.layout)
		self.add_spacer(self.layout, 20, 1, False)

		self.taskfilters = TaskFilters(self, ('anim','light','render','vfx','comp'),
		                               self._app_id, projectname=self.projectname)
		self.layout.addWidget(self.taskfilters)
		self.taskfilters.hide()

		self.add_spacer(self.layout, 1, 1, True)


		for step, widgets in self.taskfilters.things.items():
			widgets['artist_combo'].currentIndexChanged.connect(
				self._emit_filters_changed)
			#    lambda x: self.filters_changed.emit())
			widgets['status_combo'].currentIndexChanged.connect(
				self._emit_filters_changed)

		self.taskfilters.comments.changed.connect(
				self._emit_filters_changed)
		self.taskfilters.cleared.connect(
				self._emit_filters_changed)


##	def add_items(self):
##		self.__debug('')
##
##		self.setMinimumHeight(50)
##		fitte1 = QtGui.QHBoxLayout()
##		self.add_sequence_combo(None, fitte1)
##		self.add_spacer(fitte1, 10, 1, False)
##		self.add_step_combo(None, fitte1)
##		self.add_spacer(fitte1, 20, 1, True)
##
##
##		fitte2 = QtGui.QHBoxLayout()
##
##		self.taskfilters = TaskFilters(self, fitte2,
##		                            ('anim','light','render','vfx','comp'),
##		                            self._app_id,
##		                            projectname=self.projectname)
##
##		for step, widgets in self.taskfilters.things.items():
##			widgets['artist_combo'].currentIndexChanged.connect(
##				self._emit_filters_changed)
##			#    lambda x: self.filters_changed.emit())
##			widgets['status_combo'].currentIndexChanged.connect(
##				self._emit_filters_changed)
##
##		self.taskfilters.comments.changed.connect(
##				self._emit_filters_changed)
##
##		PIKK = QtGui.QVBoxLayout()
##
##		line = QtGui.QFrame(self)
##		line.setFrameShape(QtGui.QFrame.HLine)
##		line.setFrameShadow(QtGui.QFrame.Sunken)
##
##		PIKK.addLayout(fitte1)
##		self.add_spacer(PIKK, 1, 5, False)
##		PIKK.addWidget(line)
##		self.add_spacer(PIKK, 1, 5, False)
##		PIKK.addLayout(fitte2)
##		self.layout.addLayout(PIKK)

	def _emit_filters_changed(self, *x):
		self.__signal('_emit_filters_changed')
		self.filters_changed.emit()


	def add_sequence_combo(self, owner, layout):
		self.__debug('')
		self.seqCombo = SequenceComboLayout(owner, layout)
		self.seqCombo.build()
		self.seqCombo.combo.currentIndexChanged.connect(self.on_sequence_selected)
		self.seqCombo.combo.completed.connect(self.on_sequence_selected)

	def fill_seqlist(self, sequences):
		self.__debug('')
		self.seqCombo.fill_seqcombo(sequences)

	def set_seqname(self, seqname, blockSignals):
		self.__debug(seqname)
		self.seqCombo.setValue(seqname)

	def on_sequence_selected(self, *x): # signal
		self.__signal('emit sequence_selected')
		self.sequence_selected.emit(self.seqCombo.getValue())


	def add_play_button(self, owner, layout, label=''):
		return self.make_iconbutton(owner, layout, label,
		                            qicons.film.play_darktheme,
		                            self._emit_play,
		                            #iconWidth=18, iconHeight=18,
		                            tooltip = 'Play Sequence in Rv (Control+Spacebar)'
		                            )

	def add_play_selected_button(self, owner, layout, label=''):
		return self.make_iconbutton(owner, layout, label,
		                            qicons.film.play_smallArrow_darktheme,
		                            self._emit_play_selected,
		                            tooltip = 'Play Selected Shots in Rv (Spacebar)')

	def add_play_options_button(self, owner, layout, label=''):
		button = self.make_iconbutton(owner, layout, label,
		                              qicons.film.playback_config,
		                              iconWidth=21, iconHeight=17,
		                              tooltip = 'Playback options')
		menu = menus2.PlaybackOptionsMenu(self, self.DADDY.globalGridConfig)
		button.setMenu(menu)
		button.setStyleSheet(self.button_stylesheet)

		menu.set_playback_option.connect(self.set_playback_option)


##		button.setStyleSheet('''
##		QPushButton::menu-indicator {
##	        image: url(:buttonMenuArrow');
##		    left: 6px;
##	    }''')
		return button


	def add_export_button(self, owner, layout):
		self.exportButton = self.make_iconbutton(owner, layout, '',
		                                         qicons.film.film_grey,
		                                         self.export,
		                                         tooltip = 'Export shots to Quicktime with Rvio')
		return self.exportButton


	def add_step_combo(self, owner, layout):
		self.__debug('')
		steps = ('block','light','comp')
		self.stepCombo = StepCombo(owner, layout, steps=steps)
		#if not CONFIG.DOUBLE_TOOLBAR:
		#	self.stepCombo.setMaximumWidth(40)
		self.__signal('connect StepCombo.currentIndexChanged > ToolBar._emit_step_selected')
		self.stepCombo.currentIndexChanged.connect(self._emit_step_selected)


	def _emit_play(self, *x):
		self.__signal('emit play')
		self.play.emit()

	def _emit_play_selected(self, *x):
		self.__signal('emit play_selected')
		self.play_selected.emit()

	def _emit_step_selected(self, *x):
		self.__signal('emit step_selected')
		self.step_selected.emit(self.stepCombo.getValue())

	def set_step(self, step, blockSignals):
		self.__debug(step)
		try:
			self.stepCombo.setValue(step, blockSignals)
		except:
			self.__debug('stepCombo error')




##	def add_task_combos(self, step):
##		#silly_man = {'clean':'Cleanup', 'vfx':'FX', 'comp': 'Comp'}
##		self.things[step] = {}
##		label = self.things[step]['label'] = QtGui.QLabel('%s:  '%step.capitalize())
##		self.layout.addWidget(label)
##		#self.things[step]['spacer1'] = self.add_spacer(self.layout, 5, 1, False)
##		self.things[step]['spacer1'] = QtGui.QLabel(' ')
##		self.layout.addWidget(self.things[step]['spacer1'])
##
##		# task assignee combo
##		self._add_artist_combo(step)
##		#self.things[step]['spacer2'] = self.add_spacer(self.layout, 5, 1, False)
##
##		self.things[step]['spacer2'] = QtGui.QLabel(' ')
##		self.layout.addWidget(self.things[step]['spacer2'])
##
##		self._add_status_combo(step)
##
##		if step == 'comp':
##			self.things[step]['spacer3'] = QtGui.QLabel(' ')
##		else:
##			self.things[step]['spacer3'] = QtGui.QLabel('       ')
##
##		self.layout.addWidget(self.things[step]['spacer3'])
##
##
##	def _add_comments_lineedit(self):
##		self.comments = _LineEdit()
##		self.comments.setPlaceholderText('Comments')
##		#self.comments.setMaximumWidth(250)
##		self.layout.addWidget(self.comments)
##
##
##	def _add_elements_combo(self):
##		self.elements_label = QtGui.QLabel('MattePaint: ')
##		self.elements = EntityCombo()
##		self.elements.setMinimumWidth(70)
##		self.elements.setMaximumWidth(180)
##		self.elements.view().setMinimumWidth(300)
##		self.elements.view().setMinimumHeight(400)
##		self.layout.addWidget(self.elements_label)
##		self.layout.addWidget(self.elements)
##
##
##	def _add_status_combo(self, step):
##		status_combo = self.things[step]['status_combo'] = StatusCombo(self, step)
##		status_combo.setMaximumWidth(40)
##		self.layout.addWidget(status_combo)
##
##	def get_artists(self, step):
##		if self.projectname=='solan':
##			return CONFIG.page_defaults.tasks.solan.assignees[step]
##		elif self.projectname=='pelle2':
##			return CONFIG.page_defaults.tasks.pelle2.assignees[step]
##		else:
##			raise NotImplementedError('other projects')
##
##
##	def _add_artist_combo(self, step):
##		artists = CONFIG.page_defaults.tasks.solan.assignees
##		artists = [('','')]
##		#if step=='vfx':
##		#	step = 'fx'
##		step_artists = self.get_artists(step)
##		for artist in step_artists:
##			artists.append((artist.split(' ')[0], artist))
##
##		artist_combo = self.things[step]['artist_combo'] = ArtistCombo(self, artists)
##		artist_combo.ARTISTS = step_artists
##
##		artist_combo.setMaximumWidth(75)
##		self.layout.addWidget(artist_combo)
##
##		if not step_artists:
##			artist_combo.hide()
##
##
##	def _add_toolbar_config_button(self):
##		self.config_button = self.make_iconbutton(
##		    None, self.layout, '', qicons.actions.config_wrench,
##		    width=25, tooltip='Configure toolbar')
##
##		self.config_menu = SolanShotsToolbar_ConfigMenu(self, self._app_id, self.steps)
##		self.config_button.setMenu(self.config_menu)
##
##		self.config_menu.changed.connect(self.toggle_visibility)


	def setup_maya_button(self, owner, layout):
		import qshot.programs.maya.menus2 as maya_menus#import MayaCommandsMenu
		reload(maya_menus)

		self.maya_commands_button = \
		    self.make_iconbutton(owner, layout, '',
		                         qicons.maya_logo,
		                         None,
		                         tooltip = 'Maya Commands',
		                         flat = True)

		if 'maya' not in sys.executable and not 'jj' in __file__:
			self.maya_commands_button.hide()

		menu = maya_menus.MayaCommandsMenu(self, all_items=False)

		menu.cmd_submit_playblast()
		menu.cmd_playblast_cleanup()
		menu.addSeparator()

		menu.cmd_show_playlist()
		menu.cmd_show_playlist_editor()
		menu.addSeparator()

		menu.cmd_publish_shotlist()

		self.maya_commands_button.setMenu(menu)


		self.maya_commands_button.setStyleSheet(self.button_stylesheet)
		menu.setStyleSheet('QMenu::item:hover{color: RGB(255,238,194);}')


	def setup_maya_scenes_button(self, layout, owner):
		import qshot.programs.maya.menus2 as maya_menus#import MayaCommandsMenu
		reload(maya_menus)

		self.maya_scenes_button = \
	        self.make_iconbutton(owner, layout, '',
	                             qicons.filetypes.ma,
	                             None,
	                             tooltip = 'Open Maya Scenes',
	                             flat = True)
		self.maya_scenes_menu = maya_menus.MayaScenesMenu(self)
		self.maya_scenes_button.setMenu(self.maya_scenes_menu)

		self.maya_scenes_button.setStyleSheet(self.button_stylesheet)
		self.maya_scenes_menu.setStyleSheet('QMenu::item:hover{color: RGB(255,238,194);}')


	def setup_nuke_button(self):
		self.__debug('')
		self.nukeButton = \
	    self.make_iconbutton(None, self.layout, '', qicons.apps.nuke_bw,
	        #lambda x: self.show_panel.emit('take'),
	        tooltip = 'Show Take Info panel')

		menu = QtGui.QMenu(self)
		#menu.setStyleSheet('color:rgb(220,220,220)')
		self.nukeButton.setMenu(menu)
		self.nukeButton.setStyleSheet(self.no_menu_arrow)

		action = QtGui.QAction(self)
		action.setText('Create comp files/folders')
		action.triggered.connect(self.emit_submit_setup_shot)
		menu.addAction(action)

		action = QtGui.QAction(self)
		action.setText('Submit Render')
		action.setEnabled(False)
		menu.addAction(action)

		action = QtGui.QAction(self)
		action.setText('Do some shit')
		action.setEnabled(False)
		menu.addAction(action)


	def setup_maya_camera_button(self):
		self.__debug('')
		self.mayaCameraButton = \
	    self.make_iconbutton(None, self.layout, '', qicons.maya.camera,
	        #lambda x: self.show_panel.emit('take'),
	        tooltip = 'Show Take Info panel')

		import qshot.programs.maya.menus2 as maya_menus#import MayaCommandsMenu
		reload(maya_menus)

		menu = maya_menus.MayaCommandsMenu(self, all_items=False)
		menu.camera_menu(menu)
		menu.addSeparator()
		menu.imageplane_menu(menu)

		self.mayaCameraButton.setMenu(menu)
		self.mayaCameraButton.setStyleSheet(self.no_menu_arrow)


	def setup_maya_sequencer_button(self):
		self.__debug('')
		self.mayaCameraButton = \
	    self.make_iconbutton(None, self.layout, '',
		                     qicons.maya.camera_sequencer)

		import qshot.programs.maya.menus2 as maya_menus#import MayaCommandsMenu
		reload(maya_menus)

		menu = maya_menus.MayaCommandsMenu(self, all_items=False)
		menu.cmd_set_shot_handles()
		menu.cmd_fix_audio_bug()

		self.mayaCameraButton.setMenu(menu)
		self.mayaCameraButton.setStyleSheet(self.no_menu_arrow)


	def emit_submit_setup_shot(self, *x):
		self.__signal('')
		rows = self.DADDY.view().getSelected()
		seqs_shots = [(row.item.getValue('seqname'), row.item.getValue('shotname')) \
		              for row in rows]

		import projects.solan.setup_shot as setup_shot
		reload(setup_shot)
		compfiles = []
		for seq, shot in seqs_shots:
			setup_shot.setup_shot(seq, shot, test=True)


class ShotToolbar2(ShotToolbar):
	sequence_selected = QtCore.pyqtSignal(str)
	filters_changed = QtCore.pyqtSignal()
	#no_sequence_selected = QtCore.pyqtSignal(str)

	__logname = 'qgui.toolbars.ShotToolbar2'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def __init__(self,
	             parent,
	             etype='',
	             steps=None,
	             projectname='',
	             width=None,
	             height = 30,
	             horizontal = True,
	             background_color = '',
	             app_id=None): #self.centralwidget
		super(EntityToolBar, self).__init__(parent)
		self.__debug('')

		self._app_id = app_id
		self.steps = steps
		self.things = {}
		self.projectname = projectname
		self.entity_type = etype # TODO: toolbar entity_type only needed by MiscToolbar

		height = height or 16777215
		width = width or 16777215
		self.setMaximumSize(QtCore.QSize(width, height))
		self.scrollArea = self
		self.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollArea.setMaximumSize(QtCore.QSize(16777215, 80))
		self.scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.scrollArea.setWidgetResizable(True)

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 792, 83))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)


		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.addWidget(QtGui.QLabel('Sequence'))
##		self.add_play_button(None, self.horizontalLayout)
##		self.add_spacer(self.horizontalLayout, 5, 1, False)
##		self.add_play_selected_button(None, self.horizontalLayout)
		self.add_spacer(self.horizontalLayout, 10, 30, False)
		self.add_sequence_combo(None, self.horizontalLayout)
		self.add_spacer(self.horizontalLayout, 10, 1, False)
		self.add_step_combo(None, self.horizontalLayout)

		self.add_spacer(self.horizontalLayout, 10, 30, False)

		play = self.add_play_button(None, self.horizontalLayout, label='Play')
		self.add_spacer(self.horizontalLayout, 5, 1, False)
		play_selected = self.add_play_selected_button(None, self.horizontalLayout,
		                                              label='Play Selected')
		play.setMinimumWidth(55)
		play.setMaximumWidth(55)
		play_selected.setMinimumWidth(88)
		play_selected.setMaximumWidth(88)

		self.add_spacer(self.horizontalLayout, 1, 1, True)

##		self.pushButton = QtGui.QPushButton(self.scrollAreaWidgetContents)
##
##		self.horizontalLayout.addWidget(self.pushButton)
##		self.pushButton_2 = QtGui.QPushButton(self.scrollAreaWidgetContents)
##
##		self.horizontalLayout.addWidget(self.pushButton_2)
##		self.pushButton_3 = QtGui.QPushButton(self.scrollAreaWidgetContents)
##
##		self.horizontalLayout.addWidget(self.pushButton_3)
##		self.pushButton_4 = QtGui.QPushButton(self.scrollAreaWidgetContents)
##
##		self.horizontalLayout.addWidget(self.pushButton_4)
##		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
##		self.horizontalLayout.addItem(spacerItem)
		self.verticalLayout_2.addLayout(self.horizontalLayout)


		from qshot.qt.widgets.separator import Separator

		self.line = Separator(self)
##		QtGui.QFrame(self.scrollAreaWidgetContents)
##		self.line.setFrameShape(QtGui.QFrame.HLine)
##		self.line.setFrameShadow(QtGui.QFrame.Sunken)

		self.verticalLayout_2.addWidget(self.line)
#		self.horizontalLayout_2 = QtGui.QHBoxLayout()

##		self.pushButton_5 = QtGui.QPushButton(self.scrollAreaWidgetContents)
##
##		self.horizontalLayout_2.addWidget(self.pushButton_5)
##		self.pushButton_6 = QtGui.QPushButton(self.scrollAreaWidgetContents)
##
##		self.horizontalLayout_2.addWidget(self.pushButton_6)
##		self.pushButton_7 = QtGui.QPushButton(self.scrollAreaWidgetContents)
##
##		self.horizontalLayout_2.addWidget(self.pushButton_7)
##		self.pushButton_8 = QtGui.QPushButton(self.scrollAreaWidgetContents)

		self.taskfilters = TaskFilters(self, ('anim','light','render','vfx','comp'),
		                               self._app_id, projectname=self.projectname)

		for step, widgets in self.taskfilters.things.items():
			widgets['artist_combo'].currentIndexChanged.connect(
				self._emit_filters_changed)
			#    lambda x: self.filters_changed.emit())
			widgets['status_combo'].currentIndexChanged.connect(
				self._emit_filters_changed)

		self.taskfilters.comments.changed.connect(
				self._emit_filters_changed)

		self.verticalLayout_2.addWidget(self.taskfilters)

##		self.horizontalLayout_2.addWidget(self.pushButton_8)
##		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
##		self.horizontalLayout_2.addItem(spacerItem1)
##		self.verticalLayout_2.addLayout(self.horizontalLayout_2)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)



		#self.scrollAreaWidgetContents.setMargin(0)
		#self.scrollAreaWidgetContents.setSpacing(0)
		self.verticalLayout_2.setContentsMargins(0, 10, 10, 0)  # left top right bottom
		self.verticalLayout_2.setSpacing(0)
		self.horizontalLayout.setMargin(0)
		#self.horizontalLayout.setSpacing(0)
		#self.horizontalLayout_2.setMargin(0)
		#self.horizontalLayout_2.setSpacing(0)




		##	def add_items(self):
##		self.__debug('')
##
##		self.add_sequence_combo(None, self.layout)
##		self.add_spacer(self.layout, 10, 1, False)
##		self.add_step_combo(None, self.layout)
##		self.add_spacer(self.layout, 20, 1, False)
##
##		self.taskfilters = TaskFilters(self, ('anim','light','render','vfx','comp'),
##		                               self._app_id, projectname=self.projectname)
##		self.layout.addWidget(self.taskfilters)
##
##		for step, widgets in self.taskfilters.things.items():
##			widgets['artist_combo'].currentIndexChanged.connect(
##				self._emit_filters_changed)
##			#    lambda x: self.filters_changed.emit())
##			widgets['status_combo'].currentIndexChanged.connect(
##				self._emit_filters_changed)
##
##		self.taskfilters.comments.changed.connect(
##				self._emit_filters_changed)


	def add_items(self):
		self.__debug('')

		self.setMinimumHeight(60)


		PIKK = QtGui.QVBoxLayout(self)
		PIKK.setMargin(0)


		fitte1 = QtGui.QHBoxLayout()
		fitte1.setMargin(0)


		#fitte2 = QtGui.QHBoxLayout()
		#fitte1.setMargin(0)




		self.add_sequence_combo(None, fitte1)
		self.add_spacer(fitte1, 20, 1, False)
		self.add_step_combo(None, fitte1)
		self.add_spacer(fitte1, 20, 1, True)


		self.taskfilters = TaskFilters(self, ('anim','light','render','vfx','comp'),
		                               self._app_id, projectname=self.projectname)

		for step, widgets in self.taskfilters.things.items():
			widgets['artist_combo'].currentIndexChanged.connect(
				self._emit_filters_changed)
			#    lambda x: self.filters_changed.emit())
			widgets['status_combo'].currentIndexChanged.connect(
				self._emit_filters_changed)

		self.taskfilters.comments.changed.connect(
				self._emit_filters_changed)


		line = QtGui.QFrame(self)
		line.setFrameShape(QtGui.QFrame.HLine)
		line.setFrameShadow(QtGui.QFrame.Sunken)

		PIKK.addLayout(fitte1)
		self.add_spacer(PIKK, 1, 5, False)
		PIKK.addWidget(line)
		self.add_spacer(PIKK, 1, 5, False)
		PIKK.addWidget(self.taskfilters)
		self.layout.addLayout(PIKK)


##
##class Shot_LeftToolBar(ShotToolbar):
##	#button_size = (,30)
##	__logname = 'qgui.toolbars.EntityToolBar'
##	__debug = qshot.loggers.register_logger(__logname).debug
##	__signal = qshot.loggers.register_logger(__logname+'.signals').warn
##
##	def __init__(self, parent=None, DADDY=None, projectname='', width=45, *args, **kwargs):
##		self.__debug('')
##		self.DADDY = DADDY
##		self.projectname = projectname
##
##		self.button_size = (width, 30)
##
##		super(Shot_LeftToolBar, self).__init__(parent,
##		                                       horizontal=False,
##		                                       width = width,
##		                                       height = None,
##		                                       background_color = '#3c3c3c',
##		                                       *args, **kwargs)
##
##	def setupUi(self, height, width, horizontal, background_color=''):
##		super(Shot_LeftToolBar, self).setupUi(height, width, horizontal, background_color)
##
##		self.frame = QtGui.QFrame(self.scrollAreaWidgetContents)
##		self.frame.setMaximumSize(QtCore.QSize(width, height+15))
##
##		if background_color:
##			self.frame.setStyleSheet('''
##				QFrame {
##					 background-color: red;
##				 }
##				QPushButton:pressed {
##					 background-color: #3c3c3c;
##				 }''')
##		self.frame.setLayout(self.layout)
##		self.layout.setContentsMargins(0,0,0,0) # left top right bottom
##
##
##	def add_items(self):
####		self.playButton = self.add_play_button(None, self.layout)
####		self.playSelectedButton = self.add_play_selected_button(None, self.layout)
####		self.exportButton = self.add_export_button(None, self.layout)
##
##		self.add_spacer(self.layout, 1, 30, False)
##		self.playButton = self.add_play_button(None, self.layout)
##		#self.add_spacer(self.layout, 1, 5, False)
##		self.playSelectedButton = self.add_play_selected_button(None, self.layout)
##		self.playOptionsButton = self.add_play_options_button(None, self.layout)
##		self.exportButton = self.add_export_button(None, self.layout)
##
##		self.playButton.setText('')
##		self.playSelectedButton.setText('')
##		self.exportButton.setText('')
##
##		self.showPanelButton = \
##		    self.make_iconbutton(None, self.layout, '',
##		                         qicons.view.thumb_and_text_grey,
##		                         lambda x: self.show_panel.emit('take'),
##		                         tooltip = 'Show Take Info panel')
##
##		self.setup_folder_button()
##
##		self.add_spacer(self.layout, 1, 5, False)
##
##		if self.projectname == 'solan':
##			self.setup_nuke_button()
##		else:
##			if 'maya' in sys.executable:
##				self.setup_maya_button(None, self.layout)
##				self.setup_maya_camera_button()
##				self.setup_maya_sequencer_button()
##			self.setup_maya_scenes_button(self.layout, None)
##
##
##		self.add_spacer(self.layout, 30, 1222, True)
##		self.layout.setSpacing(5)
##
##	def setup_folder_button(self):
##		self.__debug('')
##		self.nukeButton = \
##	    self.make_iconbutton(None, self.layout, '',
##		                     qicons.actions.nounproject_folder_open,
##	        #lambda x: self.show_panel.emit('take'),
##		    )
##
##		menu = FolderMenu(self.nukeButton, self.DADDY)
##		self.nukeButton.setMenu(menu)
##		self.nukeButton.setStyleSheet(self.button_stylesheet)
##		menu.setStyleSheet('QMenu::item:hover{color: RGB(255,238,194);}')


##		for cmd in ('Open Comp Folder', 'Open Output Folder', 'Open Take Folder',
##		            'Open grExport Folder'):
##			action = QtGui.QAction(self)
##			action.setText(cmd)
##			action.setEnabled(False)
##			menu.addAction(action)






class _LineEdit(QtGui.QLineEdit):
	'''LineEdit with key events'''
	changed = QtCore.pyqtSignal(unicode)
	def __init__(self, parent=None):
		super(_LineEdit, self).__init__(parent)
		self.setFocusPolicy(Qt.ClickFocus)

##	def keyPressEvent(self, event):
##		# enter, return, tab
##		if event.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Backtab, Qt.Key_Tab):
##
##		elif event.key() == Qt.Key_Escape:
##			self.setText('')
##			self.changed.emit('')
##		else:
##			super(_LineEdit, self).keyPressEvent(event)


	def event(self, event):
		# The Tab and Shift+Tab keys are only passed to the widget if they are
		# not used by the focus-change mechanisms.
		if event.type() == QtCore.QEvent.KeyPress:
			if event.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Backtab, Qt.Key_Tab):
				self.changed.emit(self.text())
				return True
			elif event.key() == Qt.Key_Escape:
				self.setText('')
				self.changed.emit('')
				return True
			else:
				return super(_LineEdit, self).event(event)
		else:
			return super(_LineEdit, self).event(event)




def make_iconbutton(owner, layout, text, iconPath, signal=None,
                    flat=True, iconWidth=16, iconHeight=16, enabled=True, tooltip='',
                    width=None, height=None, focusPolicy=Qt.NoFocus):
	#self.__debug('')
	button = QtGui.QPushButton(owner)
	button.setText(text)

	if iconPath:
		button.setIcon(QtGui.QIcon(iconPath))
		button.setIconSize(QtCore.QSize(iconWidth, iconHeight))

	if layout is not None:
		layout.addWidget(button)

	if signal is not None:
##			def iconbutton_emit(name, signal):
##				self.__signal("button '%s' emit %s" % (name, signal))
##				signal.emit()
##			button.clicked.connect(lambda n=text,  sig=signal: iconbutton_emit(n, sig))
		button.clicked.connect(signal)

	button.setFlat(flat)
	button.setEnabled(enabled)

	if width:
		button.setMinimumWidth(width)
		button.setMaximumWidth(width)
	if height:
		button.setMinimumHeight(height)
		button.setMaximumHeight(height)

	if tooltip:
		button.setToolTip(tooltip)
		button.setStatusTip(tooltip)

	return button




##	def penis(self):
##		model = QtGui.QFileSystemModel()
##		model.setRootPath('')
##
##		tree = QtGui.QTreeView()
##		tree.setModel(model)
##
##		tree.setAnimated(False)
##		tree.setIndentation(20)
##		tree.setSortingEnabled(True)
##		tree.setRootIndex(model.index(r"N:/pelle2/footage"))
##		tree.clicked.connect(lambda index: model.fetchMore(index))
##
##		view = tree
##		view.header().hide()
##		view.setRootIsDecorated(True)
##		view.resize(180, 200)
##
##		combo = QtGui.QComboBox()
##		combo.setView(view)
##		combo.setModel(model)
##		combo.resize(100, 20)
##		combo.setRootModelIndex(model.index(r"N:/pelle2/footage"))
##		self.model = model
##		self.combo = combo
##		self.tree = tree
##		#combo.hide()
##		return combo

##	def set_root(self, path):
##		self.combo.setRootModelIndex(self.model.index(path))
##		self.tree.setRootIndex(self.model.index(path))