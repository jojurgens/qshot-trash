from __future__ import division
import time
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as QCONFIG
import qshot.config_tasks as config_tasks
import qshot.gui.menus
import qshot.qt.qthelpers as qth
import qshot.lib.helpers as h

import qshot.qgrid2.data as qgrid_data
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.delegates as qgrid_delegates
import qshot.qgrid2.config as QGRID_CONFIG2



##	note_count = {'open_sticky':0, 'open':0, 'open_todo':0,
##	               'open_comment':0, 'closed':0}
##	tasks = data._rowSourceData.get('tasks')
##	if isinstance(tasks, list):
##		for t in tasks:
##			if t['note_count']:
##				for k in ['open_sticky', 'open', 'open_todo', 'open_comment', 'closed']:
##					note_count[k] += t['note_count'][k]
##	if note_count['open']:
##		if note_count['open_todo']:
##			note_icon = qicons.qshot.note_yellow_10.getQPixmap()
##		else:
##			note_icon = qicons.qshot.note_10.getQPixmap()
##		painter.drawPixmap((r.x()+5),
##		                   option.rect.y()+23, note_icon)
##
##		note_count


# ==============================================================================

def __shit(): pass

class IntCell(qgrid_data.Cell):
	_lazy = True
	def setCellData(self):
		tm = time.time()
		#import locale
		#locale.setlocale(locale.LC_ALL, 'en_US')
		self.value = self._rowSourceData.get(self._columnConfig.code)
		self.value_sort = str(self.value)
		if self.value is None:
			self.value_display = ''
		elif self.value > 9999:
			self.value_display = self.value_grouping = "{:,}".format(self.value).replace(',',' ')
		else:
			self.value_display = self.value_grouping = str(self.value)
		self._cellTime = time.time()-tm
		return self.value_display