import time, datetime
_now = datetime.datetime.now

from qshot.qt import QtCore, QtGui
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal

from qshot.lib.qpath import Path
import qshot.qt.qthelpers as hlp
import qshot.config_tasks
import qshot.config as CONFIG

import qshot.qt.icons as qicons
import qshot.qgrid.controller

import qshot.gui.menus
import qshot.gui.toolbar3 as toolbar
from qshot.gui.pages.entity_page import EntityPage

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)


class PlaybackMixin(object):
	__debug = register_logger('.PlaybackMixin').debug
	__signal = register_logger('.PlaybackMixin.signals').warn

	_rvpush_tag = str(int(time.time()))

	def _mixin__init_slots_after_build(self):
		self.__debug('')

		def play(*x):
			self.__signal('call play')
			self.cmd_play(False)

		def play_selected(*x):
			self.__signal('call play (selected)')
			self.cmd_play(True)

		def play_both_solan_hack(*x):
			self.cmd_play_both_solan_hack(True)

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

			if hasattr(bar, 'play_both_solan_hack'):
				self.__signal(self.SIGNALS.connect(
				    bar, 'play_both_solan_hack', self, '_init_slots_after_build', play_both_solan_hack))

##			if hasattr(bar, 'step_selected'):
##				self.__signal(self.SIGNALS.connect(
##			        bar, 'step_selected', self, 'set_step'))

			if hasattr(bar, 'export'):
				self.__signal(self.SIGNALS.connect(
			        bar, 'export', self, 'lambda: cmd_export(True)',
			        lambda: self.cmd_export(True)))

##			if hasattr(bar, 'show_panel'):
##				self.__signal('connect toolbar.show_panel > page.show_panel')
##				bar.show_panel.connect(lambda x: self.widget.show_panel.emit(x))
##
##			if hasattr(bar, 'thumbSlider'):
##				self.__signal(self.SIGNALS.connect(
##				    bar.thumbSlider, 'valueChanged', self, '_set_thumbnail_size'))

			if hasattr(bar, 'set_playback_option'):
				self.__signal('connect set_playback_option')
				bar.set_playback_option.connect(self.set_playback_option)

		#super(PlaybackMixin, self)._init_slots_after_build()


	def _mixin__on_show_contextmenu(self, menu):
		self.__signal('')
##		self.__signal('')
##		if 'Task' in menu.__class__.__name__:
##			self._on_show_taskmenu(menu)
##			return
##
##		#menu = menu
##		#if 'qgrid' in menu.__class__.__name__: # hack
##		#	return super(SeqShotPage_Base, self)._on_show_contextmenu(menu)
##
##		#self.__signal('received '+str(menu))
##
##		if hasattr(menu, 'play'):
##			self.__signal(self.SIGNALS.connect(
##				menu, 'play', self, 'self.cmd_play(False)',
##			    lambda: self.cmd_play(False)))
##
##			self.__signal(self.SIGNALS.connect(
##				menu, 'play_selected', self, 'self.cmd_play(True)',
##			    lambda: self.cmd_play(True)))

		if hasattr(menu, 'signal_play'):
			self.__signal(self.SIGNALS.connect(
				menu, 'signal_play', self, 'self.cmd_play(False)',
			    lambda: self.cmd_play(False)))

			self.__signal(self.SIGNALS.connect(
				menu, 'signal_play_selected', self, 'self.cmd_play(True)',
			    lambda: self.cmd_play(True)))

		if hasattr(menu, 'export'):
			self.__signal(self.SIGNALS.connect(
			        menu, 'export', self, 'cmd_export'))
##
####		self.__signal(self.SIGNALS.connect(
####	        menu, 'send_mail', self, 'cmd_send_mail'))
####
####		#menu.switch_to.connect(self.switch_to)
####
####		menu.show_panel.connect(lambda x: self.widget.show_panel.emit(x))
####		menu.show_error.connect(lambda t, m: self.show_error(m, t))
##
##		super(SeqShotPage_Base, self)._on_show_contextmenu(menu)



	def _mixin__on_double_clicked(self, view, index):
		self.__signal('')
		item = index.internalPointer()
		if item:
			cell = item.cell(index)
			if cell._columnConfig['datatype'] in ('thumbnail', 'filmstrip')\
			   or 'ListView' in view.__class__.__name__:
				self.cmd_play(slectedOnly=True)


	def __commands():
		pass

	def set_playback_option(self, key, value):
		self.__debug('')
		key, value = map(str, (key, value))
		self.__debug(key+': '+value)
		if value=='True': value = True
		if value=='False': value = False
		self.config_global['playback'][key] = value

	def cmd_play_both_solan_hack(self, *x):
		slected =self.CONTROLLER.viewManager.getSelected()
		#slec = slected[0]
		for slec in slected:
			code = slec.sourcedata['code']
			animatic2 = 'N:/solan2/editorial/sequences/%s/shots/animatic2/%s_animatic2.mov' \
				% (slec.sourcedata['seqname'], slec.sourcedata['code'])
			animatic3 = 'N:/solan2_animatic3/editorial/sequences/%s/shots/anim/%s_anim_v001.mov' \
				% (slec.sourcedata['seqname'], slec.sourcedata['code'])
			import qconfig.environment as qenv
			rv = qenv.get_rv()
			cmd = '"%s" "%s" "%s"  -fps 24  -noaudio  -view defaultLayout' % (rv, animatic2, animatic3)
			# "c:/qvisten_pipeline/programfiles/rv/bin/rv.exe"   "N:/solan2/editorial/sequences/q059.0/shots/animatic2/q059.0_s001.0_animatic2.mov"
			# "N:/solan2_animatic3/editorial/sequences/q059.0/shots/anim/q059.0_s001.0_anim_v001.mov"  -fps 24  -noaudio  -view defaultLayout

			import subprocess
			prc = subprocess.Popen(cmd, shell=0)
			print prc.communicate()


	def cmd_play(self, slectedOnly=False, step=''):
		self.__debug('PLAY')
		import qshot.programs.rv.rv as rv

		if self.projectname in ('solan2_animatic','solan2_animatic2')\
		   and not self.config_global['playback'].get('quicktime_in_rv'):
			print 'SOLAN HACK: Playing Quicktimes'
			entities = self.get_selected_entities()
			options, playlist = rv.get_playlist_from_shotlist(self, entities, quicktime_TEMP_HACK=True)

			#if options.get('quicktime_in_rv'):
			if len(playlist)>10:
				self.show_error("You can have a good time or a Quicktime.\n"
				                "But you CAN'T open more than 10 movies simultaneously",
				                'Way too much, man')
				return
			import os
			for clip in playlist:
				os.startfile(clip['source'])
			return
		else:
			if not self.ENTITY_LIST2:
				self.show_error('No shots loaded')
				return

			if slectedOnly and not self.get_selected_entities():
				self.show_error('Nothing selected')
				return

			slected_entities = self.get_selected_entities()
			#get_enabled_entities =self.get_enabled_entities()

			entities = slectedOnly and self.get_selected_entities() or self.ENTITY_LIST2
			#if self.page_type == 'Sequence':


##			if self.projectname != 'solan2' \
##			   and not any([e['version_latest'] for e in entities]):
##				if slectedOnly:
##					message = 'None of the selected shots have associated image sequences. '
##				else:
##					message = 'None of the selected shots have associated image sequences. '
##				message += '\nChanging to a different pipeline step may help'
##				self.show_error(message, 'No footage found')
##				return

			if self.projectname in ('solan2_animatic','solan2_animatic2'): # solan quicktime hack
				options, playlist =\
				    rv.get_playlist_from_shotlist(self, entities,
				                                  quicktime_TEMP_HACK=True)
				playlist

			elif self.page_type=='Task':
				options = self.config_global['playback'].copy()
				options.pop('playback_format', None)
				#options.pop('rvpush', None) # cleanup
				options = dict((str(k), v) for k,v in options.items())

				playlist = rv.get_playlist_from_tasks(entities,
					                                  options['format']=='proxy')
			else:
				options, playlist = rv.get_playlist_from_shotlist(self, entities)

			if self.projectname not in ('solan2_animatic','solan2_animatic2'):
				if not playlist and self.page_type == 'Sequence':
					self.show_error('None of the selected sequences appear to have any shots.')
					return

				elif not any([e['source'] for e in playlist]):
					if self.page_type == 'Sequence':
						message = ('None of the shots belonging to the selected sequences have\n'
						           'associated image sequences. ')
					elif slectedOnly:
						message = 'None of the selected shots have associated image sequences. '
					else:
						message = 'None of the current shots have associated image sequences. '

					message += '\nChanging to a different pipeline step may help'
					self.show_error(message, 'No footage found')
					return


		rvpush_operation = options.pop('rvpush')
		if rvpush_operation=='':
			rvpush_operation = 'set'
			self._rvpush_tag = str(int(time.time()))
		outfps = 24

		rrvv = rv.Rv(playlist,
		             rvpush = True,
		             rvpush_operation = rvpush_operation,
		             rvpush_tag = self._rvpush_tag,
		             outfps = outfps,
		             **options)
		rrvv.play()
		#    or self.get_enabled_entities()
####
######		if self.threads.guess_imseqs['running']:
######			if not slectedOnly\
######			   or not all([s['image_sequence'] for s in shots]):
######				message = 'Please wait until qShot has located all image sequences'
######				self.__debug('Error Message: '+message)
######				self.show_error(message)
##
##		#kwargs.update(self.config_global['playback'])
##
##		if 'jjx' in __file__:
##			playing = self.FAEN.play(shots, **kwargs)
##		else:
##			try:
##				playing = self.FAEN.play(shots, **kwargs)
##			except Exception as err:
##				self.show_error(err, 'Yet another bug, blah blah blah')


	def cmd_export(self, *x): # decrepated
		self.__debug('')
		import qshot.scratch as scratch
		scratch.SCRATCH_EXPORT(self)


##	def cmd_send_mail(self, entity_names):
##		from qshot.gui.mail import MailWindow
##		subject = self.projectname + ': ' + entity_names
##		if not self._mail_window:
##			self._mail_window = MailWindow(self.widget, subject)
##		else:
##			self._mail_window.refresh(subject)
##		self._mail_window.show()

class SeqShotPage_Base(EntityPage):
	__debug = register_logger('.SeqShotPage_Base').debug
	__signal = register_logger('.SeqShotPage_Base.signals').warn

##
##	def set_step(self, step):
##		self.__debug('')
##		if isinstance(step, int):
##			raise TypeError('passing step as in is decrepated')
####			if self.projectname=='pelle2':
####				step = {1: 'block', 2: 'light', 3: 'comp'}[step]
####			else:
####				if step==3:
####					return
####				step = {1: 'take', 2: 'comp'}[step]
##
##		step = str(step).lower().replace(' ','_')# just to be on the safe side
##
####		if not step:# and self.projectname=='pelle2':
####			# totally new bug, wtf
####			# todo: Does this still apply?
####			prinxt 'step not set'
####			step = 'comp'
##
##		if self.toolBar:
##			self.toolBar.set_step(step, blockSignals=True)
##
##		if step==self.step:
##			return
##
##		self.step = step
##
##		if not self.ENTITY_LIST2:
##			self.__debug('no shotlist; abort')
##			return
##
##		self.GRID.reload('set_step')


####	def __build():pass
####
##	def _init_slots_after_build(self):
##		self.__debug('')
####
####		def play(*x):
####			self.__signal('call play')
####			self.cmd_play(False)
####
####		def play_selected(*x):
####			self.__signal('call play (selected)')
####			self.cmd_play(True)
##
##		for bar in ('toolBar', 'sidebar_left', 'sidebar_right', 'bottombar'):
##			bar = getattr(self, bar, None)
##			if bar is None:
##				continue
##
####			if hasattr(bar, 'play'):
####				self.__signal(self.SIGNALS.connect(
####					bar, 'play', self, '_init_slots_after_build', play))
####
####			if hasattr(bar, 'play_selected'):
####				self.__signal(self.SIGNALS.connect(
####			        bar, 'play_selected', self, '_init_slots_after_build', play_selected))
##
##			if hasattr(bar, 'step_selected'):
##				self.__signal(self.SIGNALS.connect(
##			        bar, 'step_selected', self, 'set_step'))
##
####			if hasattr(bar, 'export'):
####				self.__signal(self.SIGNALS.connect(
####			        bar, 'export', self, 'lambda: cmd_export(True)',
####			        lambda: self.cmd_export(True)))
##
##			if hasattr(bar, 'show_panel'):
##				self.__signal('connect toolbar.show_panel > page.show_panel')
##				bar.show_panel.connect(lambda x: self.widget.show_panel.emit(x))
##
##			if hasattr(bar, 'thumbSlider'):
##				self.__signal(self.SIGNALS.connect(
##				    bar.thumbSlider, 'valueChanged', self, '_set_thumbnail_size'))
##
####			if hasattr(bar, 'set_playback_option'):
####				self.__signal('connect set_playback_option')
####				bar.set_playback_option.connect(self.set_playback_option)
##
##		self._mixin__init_slots_after_build()
##		super(SeqShotPage_Base, self)._init_slots_after_build()
##
##
##	def __on_show_contextmenu(self, menu):
##		self.__signal('')
##		if 'Task' in menu.__class__.__name__:
##			self._on_show_taskmenu(menu)
##			return
##
####		menu = menu
####		#if 'qgrid' in menu.__class__.__name__: # hack
####		#	return super(SeqShotPage_Base, self)._on_show_contextmenu(menu)
##
##		#self.__signal('received '+str(menu))
##
####		self.__signal(self.SIGNALS.connect(
####	        menu, 'play', self, 'self.cmd_play(False)', lambda: self.cmd_play(False)))
####
####		self.__signal(self.SIGNALS.connect(
####	        menu, 'play_selected', self, 'self.cmd_play(True)', lambda: self.cmd_play(True)))
####
####		self.__signal(self.SIGNALS.connect(
####	        menu, 'export', self, 'cmd_export'))
##
##		self.__signal(self.SIGNALS.connect(
##	        menu, 'send_mail', self, 'cmd_send_mail'))
##
##		#menu.switch_to.connect(self.switch_to)
##
##		menu.show_panel.connect(lambda x: self.widget.show_panel.emit(x)) # decr
##		menu.show_error.connect(lambda t, m: self.show_error(m, t))
##
##		if hasattr(menu, 'signal_set_task_status'):
##			self._on_show_taskmenu(menu)
##
##		super(SeqShotPage_Base, self)._on_show_contextmenu(menu)


	def __commands():
		pass
##
##	def set_playback_option(self, key, value):
##		key, value = map(str, (key, value))
##		self.__debug(key+': '+value)
##		if value=='True': value = True
##		if value=='False': value = False
##		self.config_global['playback'][key] = value
##
##	def on_double_clicked(self, view, index):
##		item = index.internalPointer()
##		cell = item.cell(index)
##		if cell._columnConfig['code']=='thumbnail'\
##		   or 'ListView' in view.__class__.__name__:
##			self.cmd_play(slectedOnly=True)
##
##
##
##	def cmd_play(self, slectedOnly=False):
##		self.__debug('PLAY')
##
##		#self.show_error('fuck off')
##		if not self.ENTITY_LIST2:
##			self.show_error('No shots loaded')
##			return
##
##		if slectedOnly and not self.get_selected_entities():
##			self.show_error('Nothing selected')
##			return
##
##		slected_entities = self.get_selected_entities()
##		#get_enabled_entities =self.get_enabled_entities()
##
##		shots = slectedOnly and self.get_selected_entities() or self.ENTITY_LIST2
##
##		# do the ext thing
##
##
##
##
##
####		if self.projectname in ('pelle2','solan'):
####			step = 'comp'
####			rv_strings = [s['rv_strings'][step] for s in shots]
####
####			import qconfig.environment as qenv
####			rv = qenv.get_rv()
####			cmd = '"%s" %s' % (rv, ' '.join(rv_strings))
####			prinxt cmd
####			import subprocess
####			process = subprocess.Popen(cmd, shell=False,
####				                       stdout=subprocess.PIPE,
####				                       stderr=subprocess.STDOUT,
####				                       creationflags=0x08000000)
####			return self
##
####
##		import qshot.programs.rv.rv as rv
##		reloax(rv)
##		options, playback_shots = rv.get_playlist_from_shotlist(self, shots)
##
##		rvpush_operation = self.config_global['playback']['rvpush']
##		#self.rvpush_tag = ''
##		outfps = 24
##		rrvv = rv.Rv(playback_shots,
##		             rvpush_operation=rvpush_operation,
##		             rvpush_tag=RVPUSH_TAG,
##		             outfps=outfps,
##		             **options)
##		rrvv.play()
##		#    or self.get_enabled_entities()
######
########		if self.threads.guess_imseqs['running']:
########			if not slectedOnly\
########			   or not all([s['image_sequence'] for s in shots]):
########				message = 'Please wait until qShot has located all image sequences'
########				self.__debug('Error Message: '+message)
########				self.show_error(message)
####
####		#kwargs.update(self.config_global['playback'])
####
####		if 'jjx' in __file__:
####			playing = self.FAEN.play(shots, **kwargs)
####		else:
####			try:
####				playing = self.FAEN.play(shots, **kwargs)
####			except Exception as err:
####				self.show_error(err, 'Yet another bug, blah blah blah')
##
##
##	def cmd_export(self, *x):
##		self.__debug('')
##		import qshot.scratch as scratch
##		reloax(scratch)
##
##		scratch.SCRATCH_EXPORT(self)


##	def cmd_send_mail(self, entity_names):
##		from qshot.gui.mail import MailWindow
##		subject = self.projectname + ': ' + entity_names
##		if not self._mail_window:
##			self._mail_window = MailWindow(self.widget, subject)
##		else:
##			self._mail_window.refresh(subject)
##		self._mail_window.show()

