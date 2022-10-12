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

from qshot import loggers

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__+'.ViewContextMenu')
	_qubePlugins = {}

	def add_items_first(self):
		ic =  qicons
		s = 's' if len(self._menuSelectedEntities()) > 1 else ''
		self._actions = {}
		#self.overrideMenu = QtGui.QMenu(self)
		#self.overrideMenu.setTitle('Override Status')

		for menu, operation, label, icon, args, enabled in [
			#      operation               label                    icon                          args                   enable
		    (self, c.dead_play,           'Play',                   ic.film.play_smallArrow_darktheme, {},               False),
		    (self, c.dead_open_sourcedir, 'Open Source Folder',     ic.folder_open,               {},                    False),
		    (self, c.dead_open_destdir,   'Open Output Folder',     ic.folder_open,               {},                    False),
		    (self, '','','','', ''),

		    (self, c.dead_block_purge,   'Block and Purge',         None,                         {},                    False),
		    (self, c.dead_block_finish,  'Finish, then Block',      None,                         {},                    False),
		    (self, c.dead_unblock,       'Unblock',                 None,                         {},                    False),
		    (self, '','','','', ''),
		    (self, c.dead_kill,          'Kill',                    None,                         {},                    False),
		    (self, '','','','', ''),
		    (self, 'qube_copy_to_clipboard', 'Copy Job Id'+s,       ic.actions.paste,             {'what': '_id'},        True),
		    (self, 'qube_copy_to_clipboard', 'Copy Job Name'+s,     ic.actions.paste,             {'what': 'Name'},       True),
		    (self, 'qube_copy_to_clipboard', 'Copy Batch Name'+s,   ic.actions.paste,             {'what': 'Batch'},      True),
		    (self, 'qube_copy_to_clipboard', 'Copy Source Path'+s,  ic.actions.paste,             {'what': 'sourcepath'}, False),
		    (self, 'qube_copy_to_clipboard', 'Copy Output Path'+s,  ic.actions.paste,             {'what': 'OutDir'},     True)
		    ]:
			if operation=='':
				self.addSeparator()
			elif operation is None:
				# hacky way of adding submenu. Will do something better
				self.addMenu(menu)
			else:
				#callback = lambda x, op=operation, args=args: self.signal_command.emit(op, args)
				callback = partial(self.signal_command.emit, operation, args)
				action = qth.makeAction(menu, label, callback, icon, enabled=enabled)
				self._actions[operation] = action
##			self._actions[c.dead_assprobe].setEnabled(all[x['']])

##		self.makeAction('Refresh', lambda *x: self.qubeCommand('refresh'))
##		self.makeAction('Show Info', lambda *x: self.signal_command.emit('qube_show_info', {}))
	def add_items(self):
		pass

	def add_items_last(self):
		pass



import qshot.gui.menus
from __init__ import _getRenderTypes
class RenderTypeContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__+'.RenderTypeContextMenu')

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
			                lambda x, c=entry['code']: self.savePopupMenuValue(c),
			                entry['icon'])

	def savePopupMenuValue(self, value):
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