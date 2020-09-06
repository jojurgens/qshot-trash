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
from qshot.entities.render.page import _getRenderTypeIcon, QUBE_ICONS, STATUS_ROWCOLORS

import qshot.loggers2
_LOGNAME = qshot.loggers2.getLogName(__file__)

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers2.getLogger(__logname).debug
	__signal = qshot.loggers2.getLogger(__logname+'.signals').warn
	_qubePlugins = {}

	def add_items_first(self):
		s = 's' if len(self._menuSelectedEntities()) > 1 else ''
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



import qshot.gui.menus
from __init__ import _getRenderTypes
class RenderTypeContextMenu(qshot.gui.menus.ViewContextMenu):
	def __init__(self, parent, *args, **kwargs):
		firstRow = parent.CONTROLLER.sourceData()[0]
		renderTypes = _getRenderTypes(firstRow['project_id'])
		self._renderTypes = []
		for entry in renderTypes:
			entry2 = entry.copy()
			self._renderTypes.append(entry2)
			if entry2['icon']:
				entry2['icon'] = entry2['icon'].QPixmap
		super(RenderTypeContextMenu, self).__init__(parent, *args, **kwargs)

	def add_items(self):
		for entry in self._renderTypes:
			self.makeAction(entry['name'],
			                lambda x, c=entry['code']: self.save_MULTI_SHITBANG(c),
			                entry['icon'])

	def save_MULTI_SHITBANG(self, value):
		args = {
		    'column': self.first.kolumnConfig.code,
		    'entities': qshot._entity_hash(self._menuSelectedEntities()),
		    'hello': 98987,
		    'value': value
		}
		self.signal_command.emit('save_multiple_jan2017', args)

##		ids = [x.sourcedata['id'] for x in self.selected]
##		self.signal_command.emit('save_multiple', {'colname':colname,
##	                                               'ids':ids,
##	                                               'value':value})