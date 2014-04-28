import time, datetime
_now = datetime.datetime.now

from qshot.qt import QtCore, QtGui
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal

from qshot.lib.qpath import Path
import qshot.qt.qthelpers as hlp
import qshot.config_tasks
import qshot.config as CONFIG
import qshot.loggers as loggers

import qshot.qt.icons as qicons
import qshot.qgrid.controller

import qshot.shotlist
import qshot.gui.menus
import qshot.gui.threads as threads
import qshot.gui.columnconfig as columnconfig
import qshot.gui.toolbar as toolbar
from qshot.gui.pages.entity_page import EntityPage


class SeqShotPage_Base(EntityPage):
	__logname = 'qgui.entitypage_seq_shot.SeqShotPage_Base'
	__debug = loggers.register_logger(__logname).debug
	__signal = loggers.register_logger(__logname+'.signals').warn

	def _load_entitylist(self, entity_type, **args):
		entitylist_class = None
		if entity_type=='Shot':
			entitylist_class = qshot.shotlist.ShotList
		else:
			entitylist_class = qshot.shotlist.SeqList

		if 'jj' in __file__:
			entity_list = entitylist_class(**args)
		else:
			try:
				entity_list = entitylist_class(**args)
			except CONFIG.DatabaseError as err:
				self.show_error(title = 'Database error',
			                    err = ('A database error has occured. '
			                               'Please restart qShot.'
			                               '<br><br>Original message:<br>%s'\
			                               % repr(err)))
			except Exception as err:
				self.show_error(title = 'Error',
			                    err = ('An error has occured. '
			                           '<br><br>Original message:<br>%s'\
			                           % repr(err)))

		self.__debug('Got entitylist: %s items' % len(entity_list))
		return entity_list


	def set_step(self, step):
		self.__debug('')
		if isinstance(step, int):
			raise TypeError('passing step as in is decrepated')
##			if self.projectname=='pelle2':
##				step = {1: 'block', 2: 'light', 3: 'comp'}[step]
##			else:
##				if step==3:
##					return
##				step = {1: 'take', 2: 'comp'}[step]

		step = str(step).lower().replace(' ','_')# just to be on the safe side

		if not step and self.projectname=='pelle2':
			# totally new bug, wtf
			# todo: Does this still apply?
			print 'step not set'
			step = 'block'

		if hasattr(self, 'toolBar'):
			self.toolBar.set_step(step, blockSignals=True)

		if step==self.step:
			return

		self.step = step

		if not self.SHOTLIST:
			self.__debug('no shotlist; abort')
			return

		self.SHOTLIST.setvalue('step', step)
		#self.SHOTLIST.get_thumbnails()

		#self.__debug('call load')
		#self.load('set_step')
		if self.SHOTLIST:
			for row in self.data():
				latest = row['version_latest']
				latest.value_display = ''
			self._emit_layoutChanged()

		self._run_imseq_thread()


	def __build():pass

	def _init_slots_after_build(self):
		self.__debug('')

		def play(*x):
			self.__signal('call play')
			self.cmd_play(False)

		def load_vfxdesktop(selected_only):
			self.__signal('call play - load_vfxdesktop')
			self.cmd_play(selected_only, vfxdesktop=True)

		def play_selected(*x):
			self.__signal('call play (selected)')
			self.cmd_play(True)

		for bar in ('toolBar', 'sidebar_left', 'sidebar_right', 'bottombar'):
			bar = getattr(self, bar, None)
			if bar is None:
				continue

			if hasattr(bar, 'play'):
				self.__signal(self.SIGNALS.connect(
					bar, 'play', self, '_init_slots_after_build', play))

			if hasattr(bar, 'play_selected'):
				self.__signal(self.SIGNALS.connect(
			        bar, 'play_selected', self, '_init_slots_after_build', play_selected))

			if hasattr(bar, 'step_selected'):
				self.__signal(self.SIGNALS.connect(
			        bar, 'step_selected', self, 'set_step'))

			if hasattr(bar, 'export'):
				self.__signal(self.SIGNALS.connect(
			        bar, 'export', self, 'lambda: cmd_export(True)',
			        lambda: self.cmd_export(True)))

			if hasattr(bar, 'show_panel'):
				self.__signal('connect toolbar.show_panel > page.show_panel')
				bar.show_panel.connect(lambda x: self.widget.show_panel.emit(x))

			if hasattr(bar, 'thumbSlider'):
				self.__signal(self.SIGNALS.connect(
				    bar.thumbSlider, 'valueChanged', self, '_set_thumbnail_size'))

			if hasattr(bar, 'set_playback_option'):
				self.__signal('connect set_playback_option')
				bar.set_playback_option.connect(self.set_playback_option)

			if hasattr(bar, 'playOptionsMenu'):
				self.__signal('connect set_playback_option')
				bar.playOptionsMenu.load_vfxdesktop.connect(load_vfxdesktop)

		self.__signal('connect got_sequence_list > fill_seqlist')
		if hasattr(self, 'toolbar'):
			if hasattr(self.toolBar, 'things'):
				for step in qshot.config_tasks.get_steps('Shot', self.projectname):
					if step in self.toolBar.things:
						self.toolBar.things[step]['artist_combo'].changed.connect(self.load)
						self.toolBar.things[step]['status_combo'].changed.connect(self.load)

				if hasattr(self.toolBar, 'elements'):
					self.toolBar.elements.changed.connect(self.load)

				if hasattr(self.toolBar, 'taskfilters')\
			       and hasattr(self.toolBar.taskfilters, 'comments_editorial'):
					self.toolBar.taskfilters.comments_editorial.clicked.connect(self.load)

		super(SeqShotPage_Base, self)._init_slots_after_build()


	def _on_show_contextmenu(self, menu):
		self.__signal('')

		menu = menu[0]
		#if 'qgrid' in menu.__class__.__name__: # hack
		#	return super(SeqShotPage_Base, self)._on_show_contextmenu(menu)

		self.__signal('received '+str(menu))

		self.__signal(self.SIGNALS.connect(
	        menu, 'play', self, 'self.cmd_play(False)', lambda: self.cmd_play(False)))

		self.__signal(self.SIGNALS.connect(
	        menu, 'play_selected', self, 'self.cmd_play(True)', lambda: self.cmd_play(True)))

		self.__signal(self.SIGNALS.connect(
	        menu, 'export', self, 'cmd_export'))

		self.__signal(self.SIGNALS.connect(
	        menu, 'send_mail', self, 'cmd_send_mail'))

		self.__signal(self.SIGNALS.connect(
		    menu, 'refresh_thumbnails', self, 'cmd_refresh_thumbnails'))

		menu.switch_to.connect(self.switch_to)

		menu.show_panel.connect(lambda x: self.widget.show_panel.emit(x))
		menu.show_error.connect(lambda t, m: self.show_error(m, t))

		super(SeqShotPage_Base, self)._on_show_contextmenu(menu)


	def __commands():
		pass

	def set_playback_option(self, key, value):
		key, value = map(str, (key, value))
		self.__debug(key+': '+value)
		if value=='True': value = True
		if value=='False': value = False
		self.globalGridConfig['playback'][key] = value


	def cmd_play(self, slectedOnly=False, **kwargs):
		self.__debug('PLAY')

		#self.show_error('fuck off')
		if not self.SHOTLIST:
			self.show_error('No shots loaded')
			return

		if slectedOnly and not self.get_selected_entities():
			self.show_error('Nothing selected')
			return

		get_selected_entities = self.get_selected_entities()
		get_enabled_entities =self.get_enabled_entities()

		shots = slectedOnly and self.get_selected_entities()\
		    or self.get_enabled_entities()

##		if self.threads.guess_imseqs['running']:
##			if not slectedOnly\
##			   or not all([s['image_sequence'] for s in shots]):
##				message = 'Please wait until qShot has located all image sequences'
##				self.__debug('Error Message: '+message)
##				self.show_error(message)

		kwargs.update(self.globalGridConfig['playback'])

		if 'jj' in __file__:
			playing = self.SHOTLIST.play(shots, **kwargs)
		else:
			try:
				playing = self.SHOTLIST.play(shots, **kwargs)
			except Exception as err:
				self.show_error(err, 'Yet another bug, blah blah blah')


	def cmd_export(self, *x):
		self.__debug('')
		import qshot.scratch as scratch
		if CONFIG.reload_scripts: reload(scratch)
		reload(scratch)

		scratch.SCRATCH_EXPORT(self)


	def cmd_send_mail(self, entity_names):
		from qshot.gui.mail import MailWindow
		subject = self.projectname + ': ' + entity_names
		if not self._mail_window:
			self._mail_window = MailWindow(self.widget, subject)
		else:
			self._mail_window.refresh(subject)
		self._mail_window.show()


	def cmd_refresh_thumbnails(self, refresh_all=False):
		import qshot.scratch as scratch
		if CONFIG._reload: reload(scratch)
		scratch.SeqShotPage__cmd_refresh_thumbnails(self)



