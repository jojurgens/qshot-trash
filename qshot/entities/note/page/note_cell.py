# -*- coding: utf-8-*-

import time
from qshot.qt.color import Color2
import qshot.config_tasks as config_tasks
import qshot.icons2 as qicons
import qshot.lib.helpers as h
import qshot.qgrid.data
from note_delegates import _ICONS, _ICONS2
from note_delegates import NoteRowDelegate, NoteSummaryDelegate


class DateCell(qshot.qgrid.data.Cell): # from TaskCodeCell
	_lazy = True
	def set_data(self):
		tm = time.time()
		if self.value:
			d = self.value
			self.value_display = '%s\n%s' % (d.strftime('%b %d'), h.time_ago(d))
		else:
			self.value_display = ''
		self.value_sort = self.value
		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


class AuthorDateSummary(qshot.qgrid.data.Cell):
	_lazy = True
	def set_data(self):
		tm = time.time()

		author = self._rowSourceData['author'] or ''
		datestr = ''
		d = self._rowSourceData['created_at']
		if d:
			try:
				datestr = '%s<br>%s' % (d.strftime('%b %d'), h.time_ago(d))
			except:
				pass
		#self.value = d.strftime('%b %d')

		if self._rowSourceData['closed']:
			self.value_display = '<font color=grey>%s<br>%s</font>' % (author, datestr)
		else:
			self.value_display = '%s<br><font color=grey>%s</font>' % (author, datestr)
		self.value_sort = datestr

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


class ReplyCell(qshot.qgrid.data.Cell): # from TaskCodeCell
	_lazy = True
	def set_data(self):
		tm = time.time()
		self.value_display = ['',str(self.value)+' '][self.value not in (None,0)]
		self.value_sort = self.value_display
		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


class ContentCell(qshot.qgrid.data.Cell):
	grey = Color2('grey')
	_lazy = True
	def set_data(self):
##		super(ContentCell, self).set_data()
##		if self._rowSourceData['closed']:
##			self.textColor = self.grey
		tm = time.time()
		if self._rowSourceData['content']:
			if self._rowSourceData['closed']:
				self.value_display = '<font color=grey>%s</font>' \
				    % self._rowSourceData['content']
			else:
				self.value_display = self._rowSourceData['content']
		else:
			self.value_display = ''
		self.value_sort = self.value_display

		self._time = time.time()-tm
		return self.value_display



class NoteIconCell(qshot.qgrid.data.Cell): # from TaskCodeCell
	def __init__(self, *args, **kwargs):
		self._statuses = config_tasks.get_statuses('Note', '')
		super(NoteIconCell, self).__init__(*args, **kwargs)

	def set_data(self):
		tm = time.time()

		code = self._columnConfig.code
		data = self._rowSourceData.get(code)
		self.value = self.value_sort = self.value_display = data or ''
		img = None

		if code=='status' and self._rowSourceData['status']:
			if self._rowSourceData['status'] in self._statuses:
				img = self._statuses[self._rowSourceData['status']].icon.QPixmap
		if img:
			self.pixmap = self.PIXMAP(img)

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

	def PIXMAP(self, icon):
		if str(icon) not in self._pixmaps:
			self._pixmaps[str(icon)] = icon.getQPixmap()
		return self._pixmaps[str(icon)]


class EntityCell(qshot.qgrid.data.Cell):
	_pixmaps = {}
	_icons = {
        'Asset':    qicons.shotgun.Asset,
        'Shot':     qicons.shotgun.Shot,
        'Sequence': qicons.shotgun.Sequence,
        'Version':  qicons.qshot.Version
    }

	def set_data(self):
		tm = time.time()

		link_code, link_type =  self._rowSourceData['link_code'], self._rowSourceData['linked_entity_type']
		data = self._rowSourceData.get(self._columnConfig.code)
		self.value = '%s/%s' % (link_code, link_type)
		self.value_sort = link_code#'%s/%s' % (link_code, link_type)
		self.value_display = link_code

		img = self._icons.get(link_type)
		if img:
			self.pixmap = self.PIXMAP(img)
		else:
			self.pixmap = ''

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

	def PIXMAP(self, icon):
		if str(icon) not in self._pixmaps:
			self._pixmaps[str(icon)] = icon.getQPixmap()
		return self._pixmaps[str(icon)]



class ProjectEntityCell(EntityCell):
	_lazy = True
	def set_data(self):
		super(ProjectEntityCell, self).set_data()
		d = self._rowSourceData
		#link_cod = d['link_code'] or ''
		self.value_display = u'{link_code}\n({projectname})'.format(**d)
		self.value_sort = u'{projectname} {link_code})'.format(**d)
		return self.value_display


class NoteSummaryCell(NoteIconCell):
	pass