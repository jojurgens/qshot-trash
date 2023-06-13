# -*- coding: utf-8-*-

from qshot import loggers
from qshot.qt import QtCore, QtGui
import qshot.icons2 as qicons
import qshot.gui.menus
from qshot.entities.skattefunn.page import skattefunn_config as conf


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__)

	def add_items(self):
		values = []
		for key, display, _ in conf.NAMES:
			pixmap = QtGui.QPixmap(12, 12)
			pixmap.fill(QtGui.QColor(conf.COLORS[key][0]));
			icon = QtGui.QIcon()
			icon.addPixmap(pixmap)

			self.makeAction(display,
							lambda x, k=key: self.emitSave(k),
							icon)
		self.addSeparator()

		self.makeAction(u'Clear Delmål',
						lambda x: self.emitSave(''),
						qicons.randomIcon())
		self.makeAction('Not Funny',
						lambda x, k=key: self.signal_command.emit(
							'KeyPress', {'key': 'Enter', 'control': True}),
							qicons.randomIcon())
		self.addSeparator()
		self.makeAction('Ignore',
						lambda *x: self.emit_save('ignore', True),
						qicons.randomIcon())
		self.makeAction('Un-Ignore',
						lambda *x: self.emit_save('ignore', False),
						qicons.randomIcon())
		self.addSeparator()


	def add_items_first(self, *x):
		# Copy pasted what we need from the original method
		if not self.first:
			return
		conf = self.first.kolumnConfig
		if conf.code=='username':
			self.makeAction('Edit %s...' % conf.nicename, # show_multi_edit_gui
							lambda *x: self.show_multi_edit_gui(),
							icon=qicons.actions.pencil_outline)

		if conf.datatype == 'bool' and conf.editable:
			self.makeAction('Check',# % conf.nicename,
		                    lambda *x: self.emit_save(conf.code, True),
		                    icon = QtGui.QIcon(':/icons/checkBox/checked.png'))
			self.makeAction('Uncheck',# % conf.nicename,
		                    lambda *x: self.emit_save(conf.code, False),
		                    icon=QtGui.QIcon(':/icons/checkBox/unchecked.png'))

		elif len(self.selected)>1:
			if (conf.datatype in ('str','int','float')
			    and conf.editable and conf.multiEdit
			    and conf.code!='code'):
				self.makeAction('Edit %s...' % conf.nicename, # show_multi_edit_gui
				                lambda *x: self.show_multi_edit_gui(),
				                icon=qicons.actions.pencil_outline)
			elif conf.datatype in ('tags',) and conf.editable and conf.multiEdit:
				self.makeAction('Edit %s...' % conf.nicename, # show tag edit gui
				                lambda *x: self.show_multi_edit_gui('tags'),
				                icon=qicons.actions.pencil_outline)
		self.addSeparator()

	def add_items_last(self):
		self._addCopyMenu()
		self._addSelectionMenu()
		qshot.gui.menus.ViewContextMenu.add_items_last(self)


	def emitSave(self, value):
		args = {
			'colname': 'skatteactivity',
			'ids': [e['id'] for e in self.selectedEntities()],
			'value': value}
		self.signal_command.emit('save_multiple', args)