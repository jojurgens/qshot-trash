import time
from qshot.qt import QtGui, QtCore, Qt

from qshot.qt.qthelpers import makeAction
from qshot.lib.qpath import Path
import qshot.qt.icons as qicons
from qshot.qgrid.data import Cell
from qshot.qgrid.columns import Column
import qshot.loggers
import qshot.qgrid.menus
#import qshot.config_tasks
#import qshot.qt.icons as qicons

import qshot
import qshot.qgrid.config as QGRID_CONFIG2
COLORS = QGRID_CONFIG2.colors

#_status_icons = qicons.Shotgun().status

#from qshot.lib.dicts import DictMixin


PROJECT_ICONS = qshot.rootdir + '/entities/project/page'

class ProjectTypeIcons(qicons._Icons):
	__shared_state__ = {}
	_icon_path = PROJECT_ICONS + '/project_type'

	def __init__(self):
		if not self.__dict__:
			self.__dict__ = self.__shared_state__

		for ic in Path(self._icon_path).files('*.png'):
			setattr(self, ic.stem, qicons.Icon(ic))

class ProjectTechniqueIcons(ProjectTypeIcons):
	__shared_state__ = {}
	_icon_path = PROJECT_ICONS + '/technique'

class ProjectStatusIcons(ProjectTypeIcons):
	__shared_state__ = {}
	_icon_path = PROJECT_ICONS + '/status'

# ------------------------------------------------------------------------------


class ProjectStatusColumn(Column):
	_icon_class = ProjectStatusIcons
	_defaults = {
	    'datatype': 'str',
	    'code': 'status',
	    'width': 69, # todo: why not work when setting in columns config
	    'name': 'status',
	    'nicename': 'Status',
	    'listValues': ('Pitch', 'Active', 'On Hold', 'Done', 'Cleanup',
	                   'Ready to Archive', 'Archive', 'Test')
	}

	def icons(self):
		if not self.__dict__.get('_icons'):
			self._icons = self._icon_class()
		return self._icons


class ProjectTypeColumn(ProjectStatusColumn):
	_icon_class = ProjectTypeIcons
	_defaults = {
	    'datatype': 'list',
	    'code': 'project_type',
	    'name': 'project_type',
	    'width': 98,
	    'nicename': 'Type',
	    'listValues': ('Commercial','Design','Feature Film','Illustration', 'Misc',
	                   'Music Video', 'Short Film', 'Promotion', 'Reversioning',
	                   'Stills', 'Tv Series', 'Web/App')
	}



class ProjectTechniqueColumn(ProjectTypeColumn):
	_icon_class = ProjectTechniqueIcons
	_defaults = {
	    'datatype': 'str',
	    'code': 'technique',
	    'name': 'technique',
	    'nicename': 'Technique',
	    'width': 78,
	    'listValues': ('3d','2d Digital','2d hand Drawn','Editorial', 'Misc',
	                   'Stop Motion')
	}



# ------------------------------------------------------------------------------


class ProjectTypeCell(Cell):
	#_icons = qicons.ProjectTypeIcons()
	pixmaps = {}

	def set_data(self):
		tm = time.time()
		data = self._celldata
		self.value = data and data or ''
		self.value_sort = self.value
		self.value_display = self.value

		icons = self._columnConfig.icons()
		img = icons.get(self.value.lower().replace(' ','_').replace('/','_'))
		if img:
			self.pixmap = self.PIXMAP(img)
		else:
			self.pixmap = ''

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

	def PIXMAP(self, img):
		if img not in self.pixmaps:
			self.pixmaps[img] = QtGui.QPixmap(img)
		return self.pixmaps[img]


class ProjectTechniqueCell(ProjectTypeCell):
	pass

class ProjectStatusCell(ProjectTypeCell):
	pass

def sizeof_fmt(num):
	#num = num / 1024.0 / 1024.0
	for x in [' mb',' gb',' tb']:
		if num < 1024.0:
			return "%3.1f %s" % (num, x)
		num /= 1024.0

class ProjectFileSizeCell(Cell):
	def set_data(self):
		tm = time.time()

		data = self._celldata
		self.value = data and data or ''
		self.value_sort = self.value
		self.value_display = ''
		if self.value:
			self.value_display = sizeof_fmt(self.value)

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


def group(number):
	s = '%d' % number
	groups = []
	while s and s[-1].isdigit():
		groups.append(s[-3:])
		s = s[:-3]
	return s + ','.join(reversed(groups))

class ProjectFileCountCell(Cell):
	def set_data(self):
		tm = time.time()

		data = self._celldata
		self.value = data and data or ''
		self.value_sort = self.value
		self.value_display = ''
		if self.value:
			self.value_display = group(self.value)

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data



def get_icon(type, what):
	if what is None:
		return
	if type in ('type', 'project_type'):
		icons = ProjectTypeIcons()
	elif type=='status':
		icons = ProjectStatusIcons()
	elif type=='technique':
		icons = ProjectTechniqueIcons()
	else:
		raise ValueError('Unknown type: '+type)

	name = what.lower().replace(' ','_').replace('/','_')
	return icons.get(name)

# ------------------------------------------------------------------------------

import qshot.qgrid.delegates
class ProjectDelegate(qshot.qgrid.delegates.BaseDelegate):
	def paint(self, painter, option, index):

		'''Paints an icon on the left``'''

		painter.save()

		data = index.internalPointer().itemData[index.column()]

		if data['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, data)

		self.paintBackground(painter, option, index)

		if data.get('pixmap'):
			painter.drawPixmap((option.rect.left() + 2),
			                   option.rect.y()+2, data['pixmap'])

		#if data.get('pixmap'):
		#QtGui.QColor(*self.colors['text'].rgb)
		fontColor = QtGui.QColor(*COLORS['text'][1])
		painter.setPen(fontColor.toRgb())

		r = option.rect
		if r.width() > 50:
			painter.drawText(r.x() + 22,
				             r.y() + 2,
				             r.width() - 6,
				             r.height() - 2,
				             Qt.AlignLeft | Qt.AlignTop,
				             data['value_display'])
		elif r.height() > 30 and r.width() > 30:
			painter.drawText(r.x() + 2,
				             r.y() + 20,
				             r.width() - 6,
				             r.height() - 2,
				             Qt.AlignLeft | Qt.AlignTop,
				             data['value_display'])
		painter.restore()
		self.drawGrid(painter, option, index)


class ProjectContextMenu(qshot.qgrid.menus.BaseMenu):
	signal_set_status = QtCore.pyqtSignal(unicode)
	#columnConfig = ProjectStatusColumn()
	mouse_button = 'left'

	__debug = qshot.loggers.register_logger('ProjectStatusContextMenu').debug

	def __init__(self, parent, position, data, columnConfig):
		self.__debug('')
		super(ProjectContextMenu, self).__init__(parent, position)

		self.data = data
		self.columnConfig = columnConfig
		self.icons  = self.columnConfig.icons()

		self.setup_menu()


##	def emit_changed(self, status_code):
##		self.__debug('emit_set_status %s' % (status_code))
##		self.signal_set_status.emit(status_code)

	def get_icon(self, value):
		name = value.lower().replace(' ','_').replace('/','_')
		return self.icons.get(name)

	def setup_menu(self):
		self.__debug('')
		values = self.columnConfig.listValues
		for val in values:
			makeAction(self, val,
		                    lambda x, v=val: self.signal_set_status.emit(val),
		                    self.get_icon(val))

ProjectTypeColumn._defaults['cellClass'] = ProjectTypeCell
ProjectTypeColumn._defaults['cellDelegateClass'] = ProjectDelegate
#ProjectTypeColumn._defaults['cellContextMenu'] = ProjectContextMenu


ProjectTechniqueColumn._defaults['cellClass'] = ProjectTechniqueCell
ProjectTechniqueColumn._defaults['cellDelegateClass'] = ProjectDelegate
#ProjectTechniqueColumn._defaults['cellContextMenu'] = ProjectContextMenu

ProjectStatusColumn._defaults['cellClass'] = ProjectStatusCell
ProjectStatusColumn._defaults['cellDelegateClass'] = ProjectDelegate
#ProjectStatusColumn._defaults['cellContextMenu'] = ProjectContextMenu