from __future__ import print_function
from qshot import api
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.widgets as widgets
import qshot.config as CONFIG
from qshot.loggers2 import getLogger, getLogName
_LOGNAME = getLogName(__file__)


class AssetFileTypes(object):
	ITEMS = {}

	def __init__(self):
		self._default_types = ['Design', 'Reference', 'Test Render', 'Turnaround']
		#self.projectname = projectname

	def get_items(self, projectname):
		if not self.ITEMS.get(projectname):
			types = api.execute_query(("SELECT `type` FROM Assetfile "
			                           "WHERE projectname='%s' AND type IS NOT NULL and type!='' "
			                           "GROUP BY `type`") % projectname)
			types = [t['type'] for t in  types if t not in ('',None)]
			self.ITEMS[projectname] = sorted(set(self._default_types + types))
		return self.ITEMS[projectname]

	@classmethod
	def add_item(cls, projectname, text):
		cls.ITEMS.setdefault(projectname, [])
		cls.ITEMS[projectname].append(text)
		cls.ITEMS[projectname] = sorted(set(cls.ITEMS[projectname]))


class TypeCombo(widgets.EntityCombo2):
	def __init__(self, parent, select_items=None):
		super(TypeCombo, self).__init__(parent)
		self.DICT = self.__dict__
		self._cache = None
		#self._current_entities = current_entities
		#self._config_page = config_page
		#self.select_item = select_item
		self.current_items = [{'name':''}]
		if select_items:
			self.addItem('')
			for it in select_items:
				self.addItem(it)
			self.setCurrentIndex(1)
			#self.current_items = select_items
			# some massage required
##			self.data = [{'name':''}]
##			self.data.extend([{'name': x} for x in select_items])
			self.data = [{'name': x} for x in select_items]
			self.current_items = self.data
			self.ugly_hack_oh_no = select_items
		else:
			self.add_items(self.current_items, first_empty=True)
			#qth.setValue(self, select_item)
		self.PROJECTNAME_UGLY_HACK = ''

		class View(QtGui.QListView):
			def showEvent(self, event):
				self.parent().parent().refresh()
##			def selectionChanged(self, index):
##				print index.row()
####			def show(self, event):
####				self.parent().parent().refresh()

		self.setView(View(self))

	COMBO_HEIGHT = 16

	def refresh(self, projectname=''):
		if hasattr(self, 'ugly_hack_oh_no'):
			del(self.ugly_hack_oh_no)

		projectname = projectname or self.PROJECTNAME_UGLY_HACK
		if not projectname:
			try:
				projectname = self.parent().config_page['projectname']
			except:
				pass
		if not self._cache:
			self._cache = AssetFileTypes()
			#for it in self._items.items:
		items = self._cache.get_items(projectname)
		items = [{'name':x} for x in items]

		if items == self.current_items:
			return
		self.current_items = items

		self.blockSignals(True)
		self.add_items(items, 'name', True)
		self.blockSignals(False)

		height = self.COMBO_HEIGHT + (len(items) * self.COMBO_HEIGHT)
		if height < 30:
			height = 30
		if height > 150:
			height = 150
		self.view().setMinimumHeight(height)

##		# Set value if settings have been saved for this page/combo
##		if self.select_item:
##			self.set_value(self.select_item, True)

	def set_value(self, value, blockSignals=True):
		data_by_name = dict((d['name'], d) for d in self.data)
		if value in data_by_name:
			qth.setComboValue(self, value, blockSignals)
			return
		print(ValueError(value))



class TypeMenu(QtGui.QMenu):
	signal_typemenu_set_type = QtCore.pyqtSignal(str)

	def __init__(self, parent, projectname):
		super(TypeMenu, self).__init__(parent)
		self._cache = None
		self._projectname = projectname
		self.FUCK = 0
		self.items = []

	def showEvent(self, event):
		self.refresh()
		super(TypeMenu, self).showEvent(event)

	def refresh(self):
		if not self._cache:
			self._cache = AssetFileTypes()
		self.FUCK += 1
		#items = self._cache.get_items()
		self.clear()

		for typ in self._cache.get_items(self._projectname):
			if typ:
				qth.makeAction(self, typ,
					    lambda x, t=typ: self.signal_typemenu_set_type.emit(t))

		self.addSeparator()
		qth.makeAction(self, 'Add new type...', self.add_type)

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-99712')

	def add_type(self):
		dialog =  text, ok = QtGui.QInputDialog.getText(self, 'Add Type',
		                                                'Enter text:')
		if ok:
			self.signal_typemenu_set_type.emit(text)
			self._cache.add_item(self._projectname, text)


class VersionCombo(widgets.EntityCombo2):
	COMBO_HEIGHT = 16

	def refresh(self, versions=''):
		versions = [{'code': v, 'name': v} for v in versions]
		self.add_items(versions, 'name', first_empty=True)

		height = self.COMBO_HEIGHT + (len(versions) * self.COMBO_HEIGHT)
		if height < 30:
			height = 30
		if height > 150:
			height = 150
		self.view().setMinimumHeight(height)

import qshot.gui.widgets as entity_widgets
import qshot.config.tasks as config_tasks

class GalleryStepMenu(entity_widgets.EntityMenu):
	def __init__(self, parent, entities):
		super(GalleryStepMenu, self).__init__(parent)
		projectname =  list(set([x['projectname'] for x in entities]))
		linktype     = list(set([x['link_type'] for x in entities]))

		if len(projectname) != 1 or len(linktype) != 1:
			return

		steps = config_tasks.get_steps(linktype[0], projectname[0])
		current_step = list(set([x['step'] for x in entities if x['step']]))
		if len(current_step)==1:
			current_step = [st for st in steps if st['code']==current_step[0]]
			if current_step:
				current_step = current_step[0]
		else:
			current_step = None
		if not current_step:
			current_step = None

		self.add_items(steps, 'name', first_empty=False, checked=current_step)

##	def _on_changed(self, entity):
##		# EntityMenu is stupid cause it only passes one entity. Fix in 3.0
##		self._refresh_check_state(entity)
##		self.signal_entitymenu_changed.emit(entity)

