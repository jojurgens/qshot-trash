# -*- coding: utf-

import sys, time
import datetime as dt
from functools import partial
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
from qshot import Path
import qshot.entities.user.find as find
import qshot.gui.menus

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn
	_qubePlugins = {}

	def add_items_first(self):
		s = 's' if len(self.selectedEntities()) > 1 else ''
		self._actions = {}
		self.overrideMenu = QtGui.QMenu(self)
		self.overrideMenu.setTitle('Override Status')

		for menu, operation, label, icon, args in [
		    (self, c.qube_play, 'Play', qicons.film.play_smallArrow_darktheme, {}),
		    (self, c.qube_open_sourcedir, 'Open Source Folder', qicons.folder_open, {}),
		    (self, c.qube_open_destdir, 'Open Output Folder', qicons.folder_open, {}),
		    (self, '','','',''),

		    (self, c.qube_block_purge, 'Block and Purge', None, {}),
		    (self, c.qube_block_finish, 'Finish, then Block', None, {}),
		    (self, c.qube_unblock, 'Unblock', None, {}),
		    (self, '','','',''),
		    (self, c.qube_kill, 'Kill', None, {}),
		    (self, '','','',''),
		    (self, c.qube_assprobe, u'AssProbe ™', qicons.actions.search, {}),
		    (self, c.qube_assprobe_copy, u'Probe && Copy', qicons.qshot.sendoff, {}),
		    ('','','','',''),
		    (self.overrideMenu, None, None, None, None),
		    (self.overrideMenu, c.qube_override_status, 'Mark as Ignored',   qicons.balls.greyDark, {'status': 'ignored' }),
		    (self.overrideMenu, c.qube_override_status, 'Mark as Killed',    qicons.balls.brown,    {'status': 'killed'}  ),
		    (self.overrideMenu, c.qube_override_status, 'Mark as Failed',    qicons.balls.red,      {'status': 'failed'}  ),
		    (self.overrideMenu, c.qube_override_status, 'Mark as Completed', qicons.balls.blue,     {'status': 'complete'}),
		    ('','','','',''),
		    (self, 'qube_copy_to_clipboard', 'Copy Job Id'+s,      qicons.actions.paste, {'what': 'id'}),
		    (self, 'qube_copy_to_clipboard', 'Copy Job Name'+s,    qicons.actions.paste, {'what': 'name'}),
		    (self, 'qube_copy_to_clipboard', 'Copy Source Path'+s, qicons.actions.paste, {'what': 'sourcepath'}),
		    (self, 'qube_copy_to_clipboard', 'Copy Output Path'+s, qicons.actions.paste, {'what': 'destpath'}),
		    ]:
			if operation=='':
				self.addSeparator()
			elif operation is None:
				# hacky way of adding submenu. Will do something better
				self.addMenu(menu)
			else:
				#callback = lambda x, op=operation, args=args: self.signal_command.emit(op, args)
				callback = partial(self.signal_command.emit, operation, args)
				action = qth.makeAction(menu, label, callback, icon)
				self._actions[operation] = action
##			self._actions[c.qube_assprobe].setEnabled(all[x['']])

##		self.makeAction('Refresh', lambda *x: self.qubeCommand('refresh'))
##		self.makeAction('Show Info', lambda *x: self.signal_command.emit('qube_show_info', {}))
	def add_items(self):
		pass

	def add_items_last(self):
		pass

# Tried implementing ArtistView plugins, but waaay too much hassle.
# Most likely only possible with Python 2.6

##slected = self.selectedEntities()
##for label, plugin in [('Retry', 'QubeMenuJobBlock'),
##                      ('Kill', 'QubeMenuJobKill'),
##                      ('Retry Failed Frames', 'QubeMenuJobRetryFailedFrames'),
##                      ('Browse Output Dir', 'QubeMenuJobBrowser')]:
##	self.makeAction(label, lambda x, pl=plugin: self.executePlugin(pl))

##def _loadPlugins(self):
##	try:
##		import qb
##	except:
##		import sys
##		sys.path.append(r'C:\qvisten_pipeline\python\qube_api')
##	import qshot.entities.render.page.artistview_plugins.QubeMenuJobBlock as QubeMenuJobBlock
##	import qshot.entities.render.page.artistview_plugins.QubeMenuJobKill as QubeMenuJobKill
##	import qshot.entities.render.page.artistview_plugins.QubeMenuJobRetryFailedFrames as QubeMenuJobRetryFailedFrames
##	import qshot.entities.render.page.artistview_plugins.QubeMenuJobBrowser as QubeMenuJobBrowser
##	self._qubePlugins.update({
##	    'QubeMenuJobBlock': QubeMenuJobBlock.UserUIPlugin(),
##	    'QubeMenuJobKill': QubeMenuJobKill.UserUIPlugin(),
##	    'QubeMenuJobRetryFailedFrames': QubeMenuJobRetryFailedFrames.UserUIPlugin(),
##	    'QubeMenuJobBrowser': QubeMenuJobBrowser.UserUIPlugin(),
##	})
##
##def executePlugin(self, what):
##	if not self._qubePlugins:
##		self._loadPlugins()
##
##	import qb
##	jobs = qb.jobinfo(id=[x['id'] for x in self.selectedEntities()], fields=['agenda'])
##	jobs[0].frames = jobs[0]['agenda']
##
##	plugin = self._qubePlugins[what]
##
##	if hasattr(plugin, 'askUser'):
##		ask = plugin.askUser(jobs=jobs)
##
##		if not self.APP.show_question2(ask['text'],
##		                               title = ask['title'],
##		                               #detailed_text = ask['detailed_text'],
##		                               informative_text = ask['info_text']):
##			return
##	plugin.run(jobs=jobs)