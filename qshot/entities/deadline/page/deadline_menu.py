# -*- coding: utf-

from functools import partial
from qshot import constants as c
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.menus

from qshot import loggers

_TOOLTIPS = {
	'RequeueJob':'Requeues a Job. All rendering and completed Tasks for the Job will be requeued'
}

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__+'.ViewContextMenu')
	_qubePlugins = {}

	def add_items_first(self):
		ic =  qicons
		s = 's' if len(self._menuSelectedEntities()) > 1 else ''
		dead = qicons.apps.deadline
		self._actions = {}
		dc = qshot.constants.deadline
		for menu, operation, label, icon, args in [
			#      operation          label                    icon              args
		    (self, dc.play,           'Play',                  ic.film.play_smallArrow_darktheme, {}),
		    (self, dc.open_destdir,   'Open Output Folder',    ic.folder_open,   {}),
		    (self, '','','',''),

			(self, dc.command,       'Suspend Job',         dead, {'operation': 'SuspendJob', 'confirm': True}),
			(self, dc.command,       'Resume Job',          dead, {'operation': 'ResumeJob', 'confirm': True}),
			(self, dc.command,       'Requeue Job',         dead, {'operation': 'RequeueJob', 'confirm': True}),
		    (self, '','','',''),
		    (self, dc.set_clipboard, 'Copy Job Id'+s,       ic.actions.paste, {'what': '_id'}),
		    (self, dc.set_clipboard, 'Copy Job Name'+s,     ic.actions.paste, {'what': 'Name'}),
		    (self, dc.set_clipboard, 'Copy Batch Name'+s,   ic.actions.paste, {'what': 'Batch'}),
		    (self, dc.set_clipboard, 'Copy Output Path'+s,  ic.actions.paste, {'what': 'OutDir'}),
		    ]:
			if operation=='':
				self.addSeparator()
			else:
				callback = partial(self.signal_command.emit, operation, args)
				action = qth.makeAction(menu, label, callback, icon,
										tooltip=_TOOLTIPS.get(args.get('operation'), ''))
				self._actions[operation] = action

	def add_items(self):
		pass

	def add_items_last(self):
		pass