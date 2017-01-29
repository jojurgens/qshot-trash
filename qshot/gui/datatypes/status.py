##import time
##import qshot
##from qshot.qt import QtGui, QtCore
##import qshot.icons2 as qicons
##import qshot.loggers
##from qshot.gui.menus import ViewContextMenu
##import qshot.config_tasks
##if qshot.QGRID1:
##	import qshot.qgrid.data as qgrid_data
##	import qshot.qgrid.columns as qgrid_columns
##	import qshot.qgrid.delegates_base as qgrid_delegates_base
##else:
##	import qshot.qgrid2.data as qgrid_data
##	import qshot.qgrid2.columns as qgrid_columns
##	import qshot.qgrid2.delegates_base as qgrid_delegates_base
##
##
##class StatusColumn(qgrid_columns.Column):
##	_defaults = {
##	    'datatype': 'status',
##	    'name': 'status',
##	    'nicename': 'Status',
##	    'cellClass': 123, # defined below
##	    'cellDelegateClass': 123, # defined below
##	    'cellContextMenu': 123 # defined below
##	}
##
##	def contextmenu(self):
##		return None
##
##	def save(self):
##		pass
##
##class StatusCell(qgrid_data.Cell):
##	_icons = qshot.config_tasks.STATUSES._icons
##	_setDataForSorting = False
##	pixmaps_fucketi = {}
##
##	# todo: Only TaskSummaryCell inherits from this (i think)
##	def setCellData(self):
##		tm = time.time()
##
##		data = self._celldata
##		self.value = data or 'banankuk'
##		if isinstance(data, basestring):
##			status = data
##		else:
##			status = data.get('status', data.get('status_list', data.get('sg_status_list')))
##
##		status_icon, status_text = self.get_icon(status)
##		self.value = data
##		self.value_display = status_icon and status_icon or status_text
##
##		self._cellTime = time.time()-tm
##
##	def getStatusIcon(self, status):
##		return self._icons.get(status, self._icons['deflickered'])
##
##	def get_icon_html(self, status):
##		if not status:
##			self.url = ''
##			return '',''
##
##		status_icon = ''
##		img = self._icons.get(status)
##		if img:
##			status_icon = '<img src="file:///%s">' % img
##			self.pixmap = self.PIXMAP(img)
##			self.url = 'file:///' + unicode(img)
##		else:
##			self.pixmap = ''
##
##		status_nicename = ''
##		if status not in qshot.config_tasks.STATUSES:
##			if status.lower() in qshot.config_tasks.STATUSES:
##				status_nicename = qshot.config_tasks.STATUSES[status.lower()].name
##			else:
##				status_nicename = status
##		else:
##			status_nicename = qshot.config_tasks.STATUSES.get(status).name
##
##		return status_icon, status_nicename
##
##	def PIXMAP(self, img):
##		if img not in self.pixmaps_fucketi:
##			self.pixmaps_fucketi[img] = QtGui.QPixmap(img)
##		return self.pixmaps_fucketi[img]
##
##
##class StatusDelegate(qgrid_delegates_base.BaseDelegate):
##	def paint(self, painter, option, index, data=None, pth=''):
##		'''Derived from ``camelot.view.controls.delegates.imagedelegate``'''
##		cell = self.getData(index, True)
##
##		if data['isGroupingRow']:
##			return self.paintGroupRow(painter, option, index)
##		self.paintBackground(painter, option, index)
##		if data['pixmap']:
##			painter.drawPixmap((option.rect.width() - data['pixmap'].rect().width()) / 2 + option.rect.x(),
##				               option.rect.y() + 3, data['pixmap'])
##
##
##class StatusContextMenu(ViewContextMenu):
##	set_status = QtCore.pyqtSignal(unicode, list, unicode)
##	#column_config = StatusColumn()
##
##	__debug = qshot.loggers.register_logger('StatusContextMenu').debug
##
##	def __init__(self, parent, position):
##		self.__debug('')
##		super(StatusContextMenu, self).__init__(parent, position)
##
##
##	def setup_menu(self):
##		self.__debug('')
##		projectname = self.data['projectname']
##		statuses = qshot.config_tasks.get_statuses('Shot', projectname, self.step)
##
##		for status in statuses:
##			self.makeAction(status.name + ' (%s)' % status.code,
##			                lambda x, status_code=status.code: self.emit_set_status(ids, status_code),
##			                status.icon.getQIcon())
##
##	def emit_set_status(self, ids, status_code):
##		self.__debug('emit_set_status %s - %s' % (ids, status_code))
##		self.set_status.emit(ids, status_code)
##
##
##StatusColumn._defaults['cellClass'] = StatusCell
##StatusColumn._defaults['cellDelegateClass'] = StatusDelegate
##StatusColumn._defaults['cellContextMenu'] = StatusContextMenu