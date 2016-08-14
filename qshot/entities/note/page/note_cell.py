# -*- coding: utf-8-*-

import os, time
from qshot.qt import QtCore,QtGui,Qt
Qc,Qg = QtCore, QtGui
import qshot.lib.helpers as h
import qshot.icons2 as qicons
import qshot.qgrid.data
import qshot.entities.qgrid_entities as qgrid_entities
import qshot.config_tasks as config_tasks

_ICONS = qicons.noteIcons()
_iconpath = r'C:\qvisten_pipeline\qshot\qshot\entities\note\ui'
_iconpath = os.path.dirname(os.path.dirname(__file__))+'/ui'
_ICONS = {
    'type': {
        'sticky':  qicons.Icon(_iconpath+'/sticky.png'),
        'comment': qicons.Icon(_iconpath+'/info.png'),
        'todo':    qicons.Icon(_iconpath+'/todo.png')
    },
    'status': {
        'unread': qicons.shotgun.rdy,
        'read': qicons.shotgun.fin,
        'ip': qicons.shotgun.ip,
        'rev': qicons.shotgun.rev,
        'apr': qicons.shotgun.apr,
        'closed': qicons.shotgun.omt
    }
}
_ICONS2 = {
    'type': [
        ('sticky',  'Sticky', qicons.Icon(_iconpath+'/sticky.png')),
        ('comment', 'Info',   qicons.Icon(_iconpath+'/info.png')),
        ('todo',    'ToDo',   qicons.Icon(_iconpath+'/todo.png'))
    ],
    'status': [
        #('unread', 'Unread',      qicons.shotgun.rdy),
        ('ready',   'Ready',        qicons.shotgun.rdy),
        ('ip',     'In Progress', qicons.shotgun.ip),
        ('rev',    'To Approval', qicons.shotgun.rev),
        ('apr',    'Approved',    qicons.shotgun.apr),
        ('apr',    'Rejected',    qicons.shotgun.rej),
        ('closed', 'Closed',      qicons.shotgun.omt)
    ]
}

class DateCell(qshot.qgrid.data.Cell): # from TaskCodeCell
	_lazy = True
	def set_data(self):
		tm = time.time()
		self.value_display = ''
		if self.value:
			d = self.value
			self.value_display = '%s\n%s' % (d.strftime('%b %d'), h.time_ago(d))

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

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

from qshot.qt.color import Color2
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

		self._time = time.time()-tm
		return self.value_display
##	setGridDatax = set_data


class NoteIconCell(qshot.qgrid.data.Cell): # from TaskCodeCell
	def set_data(self):
		tm = time.time()

		code = self._columnConfig.code
		data = self._rowSourceData.get(code)
		self.value =  self.value_sort = self.value_display = data or ''
		img = None
		if code=='status' and self._rowSourceData['closed']:
			img = _ICONS['status']['closed']
		elif self.value:
			if code=='status' and self.value != 'todo':
				pass # no status on sticky and comment (for now)
			img = _ICONS[code].get(self.value)
		if img:
			self.pixmap = self.PIXMAP(img)

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


	def PIXMAP(self, icon):
		if str(icon) not in self._pixmaps:
			self._pixmaps[str(icon)] = icon.getQPixmap()
		return self._pixmaps[str(icon)]



#-------------------------------------------------------------------------------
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

class ProjectEntityDelegate(qgrid_entities.IconTextDelegate):
	pass
class AllShitCell(NoteIconCell):
	pass

class AllShitDelegate(qgrid_entities.IconTextDelegate):
	gridColor = 50
	extraSpace = 10
	extraSpaceLeft = 2
	extraSpaceRight = 2
	grey = 180
	greyDark = 150
	_icons = _ICONS
	def __init__(self, *args, **kwargs):
		super(AllShitDelegate, self).__init__(*args, **kwargs)
		if not self._icons:
			self.__class__._icons = qicons.noteIcons()
		self.delegateConfig['showColumnBorders'] = True
		self._steps = {}
		for etype in ('Shot','Sequence','Asset'):
			self._steps[etype] = dict((x.code,x.icon.getQPixmap())
			                          for x in config_tasks.get_steps3(etype, ''))


		self.subjectFont = Qg.QFont()
		self.subjectFont.setWeight(75)
		self.subjectFont.setBold(True)
		self.subjectFontMetrics = QtGui.QFontMetrics(self.subjectFont)
		self.subjectPens = [QtGui.QPen(self.cachedColors('fontColor')),
		                    QtGui.QPen(self.cachedColors('veryDimmed'))]

	def paint(self, painter, option, index):
		'''Derived from ``camelot.view.controls.delegates.imagedelegate``'''
		item = index.internalPointer()#.itemData[index.column()]
		if item.isGroupingRow: # This must be at beginning of all paint methods, if they call super
			return self.paintGroupRow(painter, option, index)

		cell = item.getRowCell(index.column(), eager=True)
		rowdata = item._sourceData_
		#kuk = cell.value_display

		self.paintBackground(painter, option, index, cell)

		rect = option.rect
		x,y,w,r,b = rect.x(), rect.y(), rect.width(), rect.right(), rect.bottom()
		x += 3 + self.extraSpaceLeft
		y += 3
		if self.extraSpace:
			y += (self.extraSpace / 2)

		align = Qt.AlignLeft|Qt.AlignTop
		grey = self.greyDark if rowdata['closed'] else self.grey

		# STEP
		link_type = rowdata['linked_entity_type']
		step = rowdata['step']
		if not step and rowdata['author'] \
		   and rowdata['author'].lower() in ('unit','morten.s','janne'):
			# solan hack
			step = 'shoot'
		if link_type:
			stepIcon = self._steps[link_type].get(step)
			if stepIcon:
				painter.drawPixmap(x,y, stepIcon)

		noteType = rowdata['type']
		if noteType:
			painter.drawPixmap(r-16-self.extraSpaceRight, y,
			                   self._icons['type'][noteType].QPixmap)#.getQPixmap()
			rightIconOffset = 17 + self.extraSpaceRight
		else:
			rightIconOffset = 0
		painter.save()

		subject = rowdata['subject']
		if subject:
			subject = subject.capitalize()
		elif rowdata['step']:
			subject = rowdata['step'].capitalize()

		rightTextOffset = self.subjectFontMetrics.width(rowdata['author'])
		rightTextStart = r-rightTextOffset-rightIconOffset

##		painter.drawText(x+18, y, rightTextStart-25, 20,
##	                     align, 'w:%s r:%s txof:%s icof:%s' % (w, r, rightTextOffset, rightIconOffset))
		iconWidth = 20 if step=='shoot' else 18 # hack - camera icon too wide

		# draw subject
		textColor = (self.cachedColors('veryDimmed') if rowdata['closed']
			         else self.cachedColors('fontColor'))

		painter.setFont(self.subjectFont)
		painter.setPen(self.subjectPens[rowdata['closed'] or 0])
		painter.setPen(QtGui.QPen(self.cachedColors('fontColor')))

		painter.drawText(x + iconWidth, y,
		                 rightTextStart-25, 20, align,
		                 subject)
##		                 'w:%s r:%s txof:%s icof:%s' % (w, r, rightTextOffset, rightIconOffset))

		# remove bold font, reapply color
		painter.restore()
		painter.setPen(self.subjectPens[rowdata['closed'] or 0])
		painter.setPen(QtGui.QPen(self.cachedColors('fontColor')))
		painter.save()

		if rowdata['content']:
			content = rowdata['content'].replace('\n', ' - ').replace('  ', ' ')
			painter.drawText(x, y+16, w, 16, align, content)


		# AUTHOR
		painter.setPen(QtGui.QPen(Qg.QColor(grey,grey,grey)))
		painter.drawText(rightTextStart, y,
		                 rightTextOffset-2, 20,
		                 Qt.AlignRight|Qt.AlignTop, rowdata['author'])
		if not rowdata['closed']:
			painter.restore()

		if rowdata['closed']:
			painter.restore()

	def sizeHint(self, option, index):
		#requiredHeight = 35 * self.parent().model().rowCount() - 2
		#if self.parent().height() < requiredHeight:
		#	return Qc.QSize(1, 18)
		return Qc.QSize(1, 38 + self.extraSpace)

	def drawGrid(self, painter, option, index, drawTopGridLine=False):
		if QtGui.qt5:
			return
		painter.save()
		data = index.model().data(index, Qt.UserRole)
		painter.setBrush(Qt.NoBrush)
##		painter.setPen(Qg.QColor(self.gridColor,self.gridColor,self.gridColor))
##		painter.setPen(Qg.QColor(99,99,99))
##		x = 40
##		painter.setPen(Qg.QColor(33,33,33))

		x=150
		pen = QtGui.QPen(QtGui .QColor(x,x,x))
		pen.setWidthF(0.4)
		painter.setPen(pen)

		# draw the lines
		lines = []
		rect = option.rect
		x,y,r,b = rect.x(),rect.y(),rect.right(),rect.bottom()
		#lines.append(Qc.QLine(x, y, x, b))
		lines.append(Qc.QLine(x, b, r, b))
		#lines.append(Qc.QLine(x, y, r, y))
		#lines.append(Qc.QLine(r, y, r, b))

		painter.drawLines(lines)
		painter.restore()


	def getColors(self, painter, option, index, cell):
		columnCode = cell._columnConfig['code']
		fontColor = self.cachedColors()['fontColor']

		HOVER = self.delegateConfig['hoverRows']\
		    and (option.state & QtGui.QStyle.State_MouseOver)\
		    and not (isinstance(cell.value, dict) and 'filmstrip' in cell.value)

		if self.delegateConfig['highlightSelectedRow']\
		     and (option.state & QtGui.QStyle.State_Selected):
			if index.row() % 2==0:
				backgroundColor = self.cachedColors()['rowSelectedDark']
				if HOVER:
					backgroundColor = self.cachedColors()['rowSelectedDark_hover']
			else:
				backgroundColor = self.cachedColors()['rowSelected']
				if HOVER:
					backgroundColor = self.cachedColors()['rowSelected_hover']

			self.__colorWhere = 2

		elif HOVER:
			if index.row() % 2==0:
				backgroundColor = self.cachedColors()['rowHover']
			else:
				backgroundColor = self.cachedColors()['rowHover']
			self.__colorWhere = 8

		else:
			# default colors
			if index.row()%2==0:
				# dark/light are wrong!
				backgroundColor = self.cachedColors('rowDarkRefactor')  # 57
				backgroundColor = self.cachedColors('note:rowLight')  # 57
				return fontColor, QtGui.QBrush(QtGui.QColor(70,70,70))
				self.__colorWhere = 9
			else:
				backgroundColor = self.cachedColors('rowLightRefactor')  # 65
				backgroundColor = self.cachedColors('note:rowDark')  # 65
				return fontColor, QtGui.QBrush(QtGui.QColor(65,65,65))
				self.__colorWhere = 10

		return fontColor, backgroundColor.qbrush
