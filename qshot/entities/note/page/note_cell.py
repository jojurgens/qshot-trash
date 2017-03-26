# -*- coding: utf-8-*-

import os, time
import qshot
from qshot.qt import QtCore,QtGui,Qt
from qshot.qt.QtGui import QColor, QPen
from qshot.qt.color import Color2
import qshot.configg.gui as config_gui
import qshot.lib.helpers as h
import qshot.icons2 as qicons
import qshot.qgrid2.data as qgrid_data
import qshot.config_tasks as config_tasks
if qshot._QSHOT_3:
	import qshot.entities.qgrid_entities as qgrid_entities
else:
	import qshot.entities.qgrid as qgrid_entities

_ICONS = qicons.noteIcons()
_iconpath = os.path.dirname(os.path.dirname(__file__))+'/ui/icons'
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

class DateCell(qgrid_data.Cell): # from TaskCodeCell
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

class AuthorDateSummary(qgrid_data.Cell):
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

class ReplyCell(qgrid_data.Cell): # from TaskCodeCell
	_lazy = True
	def set_data(self):
		tm = time.time()
		self.value_display = ['',str(self.value)+' '][self.value not in (None,0)]
		self.value_sort = self.value_display
		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


class ContentCell(qgrid_data.Cell):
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



class NoteIconCell(qgrid_data.Cell): # from TaskCodeCell
	def set_data(self):
		tm = time.time()

		code = self._columnConfig.code
		data = self._rowSourceData.get(code)
		self.value = self.value_sort = self.value_display = data or ''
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


class EntityCell(qgrid_data.Cell):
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


class NoteRowDelegate(qgrid_entities.IconTextDelegate):
	gridColor = 50
	extraSpace = 10
	extraSpaceLeft = 2
	extraSpaceRight = 2
	grey = 180
	greyDark = 150
	_icons = _ICONS

	def __init__(self, *args, **kwargs):
		super(NoteRowDelegate, self).__init__(*args, **kwargs)
		if not self._icons:
			self.__class__._icons = qicons.noteIcons()
		self.compact = False
		self.delegateConfig['showColumnBorders'] = True


	def sizeHint(self, option, index):
		#requiredHeight = 35 * self.parent().model().rowCount() - 2
		#if self.parent().height() < requiredHeight:
		#	return QtCore.QSize(1, 18)
		item = index.internalPointer()
		if self.compact:
			return QtCore.QSize(1, 25)
		if item._sourceData_ and item._sourceData_['content']:
			return QtCore.QSize(1, 38 + self.extraSpace)
		else:
			return QtCore.QSize(1, 30)


	def drawGrid(self, painter, option, index, drawTopGridLine=False):
		if self.compact:
			return
		painter.save()
		data = index.model().data(index, Qt.UserRole)
		painter.setBrush(Qt.NoBrush)

		x=150
		pen = QPen(QColor(x,x,x))
		pen.setWidthF(0.4)
		painter.setPen(pen)

		lines = []
		rect = option.rect
		x,y,r,b = rect.x(),rect.y(),rect.right(),rect.bottom()
		lines.append(QtCore.QLine(x, b, r, b))

		painter.drawLines(lines)
		painter.restore()


	def getColors(self, painter, option, index, cell):
		cachedColors = self.cachedColors()
		columnCode = cell._columnConfig['code']
		fontColor = cachedColors['fontColor']

		if cell.highlighted:
			backgroundBrush = QtGui.QBrush(QtGui.QColor(*cell.highlight_color))
			return fontColor, backgroundBrush

		HOVER = self.delegateConfig['hoverRows']\
		    and (option.state & QtGui.QStyle.State_MouseOver)\
		    and not (isinstance(cell.value, dict) and 'filmstrip' in cell.value)

		if self.delegateConfig['highlightSelectedRow']\
		     and (option.state & QtGui.QStyle.State_Selected):
			if index.row() % 2==0:
				backgroundColor = cachedColors['rowSelectedDark']
				if HOVER:
					backgroundColor = cachedColors['rowSelectedDark_hover']
			else:
				backgroundColor = cachedColors['rowSelected']
				if HOVER:
					backgroundColor = cachedColors['rowSelected_hover']

			self.__colorWhere = 2

		elif HOVER:
			if index.row() % 2==0:
				backgroundColor = cachedColors['rowHover']
			else:
				backgroundColor = cachedColors['rowHover']
			self.__colorWhere = 8

		else:
			# default colors
			if index.row()%2==0:
				# dark/light are wrong!
				backgroundColor = self.cachedColors('brush_rowLight')  # 57
				#backgroundColor = self.cachedColors('note:rowLight')  # 57
				return fontColor, backgroundColor
				self.__colorWhere = 9
			else:
				backgroundColor = self.cachedColors('brush_rowDark')  # 65
				#backgroundColor = self.cachedColors('note:rowDark')  # 65
				return fontColor, backgroundColor
				self.__colorWhere = 10

		return fontColor, backgroundColor.qbrush

# notebranch
##	def cachedColors(self, color=''):
##		gridColors = config_gui.look['colors']['grid_note']
##		if not hasattr(self, '_cach2edColors'):
##			self._cachedColors = {
##			    'rowSelected':     Color2(gridColors['rowSelected']),
##			    'rowHover':        Color2(gridColors['rowHover']),
##			    'fontColor':       Color2(gridColors['text']).qcolor.toRgb(),
##			    'font_QColor':     Color2(gridColors['text']).qcolor,
##			    'textDimmed':      QtGui.QColor(175,175,175),
##
##			    'rowLight': Color2(gridColors['rowLight']),
##			    'rowDark':  Color2(gridColors['rowDark']),
##
##			    'brush_rowLight': QtGui.QBrush(QtGui.QColor(*gridColors['rowLight'])),
##			    'brush_rowDark':  QtGui.QBrush(QtGui.QColor(*gridColors['rowDark'])),
##
##			    'note:rowLight': Color2(gridColors['rowLight']),
##			    'note:rowDark':  Color2(gridColors['rowDark']),
##
##			    'rowLightRefactor': Color2(gridColors['rowLight']),
##			    'rowDarkRefactor':  Color2(gridColors['rowDark']),
##
##			    #'note:rowLight': Color2(gridColors['rowLight']),
##			    #'note:rowDark':  Color2(gridColors['rowDark']),
##
##			    'gridLines':        Color2(gridColors['gridLines']),
##			    'textDimmed':       QtGui.QColor(175,175,175),
##			    'veryDimmed':       QtGui.QColor(140,140,140)
##			}
##			# hard coded hack to use lighter hover and selection colors if light gui
##			if gridColors['rowDark'][0] > 150 or gridColors['rowDark'][0] > 150:
##				self._cachedColors['rowHover'] = Color2(gridColors['light:rowHover'])
##				self._cachedColors['rowSelected'] = Color2(gridColors['light:rowSelected'])
##
##			self._cachedColors['rowSelectedDark']       = self._cachedColors['rowSelected'].hsvChange(200, 0, 10)
##			self._cachedColors['rowSelected_hover']     = self._cachedColors['rowSelected'].hsvChange(0, 10, 23)
##			self._cachedColors['rowSelectedDark_hover'] = self._cachedColors['rowSelectedDark'].hsvChange(0, 10, 23)
##			self._cachedColors['rowVerticalSelect']     = self._cachedColors['rowSelected'].hsvChange(0, 20, 0)
##			self._cachedColors['rowVerticalSelectDark'] = self._cachedColors['rowSelected'].hsvChange(0, 20, 10)
##
##		if color:
##			return self._cachedColors[color]
##		else:
##			return self._cachedColors


class NoteSummaryCell(NoteIconCell):
	pass

class NoteSummaryDelegate(NoteRowDelegate):

	def __init__(self, *args, **kwargs):
		super(NoteSummaryDelegate, self).__init__(*args, **kwargs)

		self._steps = {}
		for etype in ('Shot','Sequence','Asset'):
			self._steps[etype] = dict((x.code,x.icon.getQPixmap())
			                          for x in config_tasks.get_steps3(etype, ''))
		self._steps['Version'] = self._steps['Shot']
		self._steps['Assetfile'] = self._steps['Sequence'].copy()
		self._steps['Assetfile'].update(self._steps['Shot'])
		self._steps['Take'] = [self._steps['Shot']['shoot']]

		self.subjectFont = QtGui.QFont()
		self.subjectFont.setWeight(75)
		self.subjectFont.setBold(True)
		self.subjectFontMetrics = QtGui.QFontMetrics(self.subjectFont)
		self.subjectPens = [QPen(self.cachedColors('fontColor')),
		                    QPen(self.cachedColors('veryDimmed'))]

		self.authorPen = QPen(QColor(170,170,170))
		self.authorDarkPen = QPen(QColor(170,170,170))


	def paint(self, painter, option, index):
		item = index.internalPointer()#.itemData[index.column()]
		if item.isGroupingRow: # This must be at beginning of all paint methods, if they call super
			return self.paintGroupRow(painter, option, index)

		if qshot.QSHOT_3:
			cell = item.getRowCell(index.column(), eager=True)
		else:
			cell = item.itemData[index.column()]
		rowdata = item._sourceData_

		# notebranch 3: Refactor this to new style
		self.paintBackground(painter, option, index, cell._columnConfig)

		rect = option.rect
		x,y,w,r,b = rect.x(), rect.y(), rect.width(), rect.right(), rect.bottom()

		x += 3 + self.extraSpaceLeft
		y += 3
		if self.extraSpace and not self.compact:
			y += (self.extraSpace / 2)

		align = Qt.AlignLeft|Qt.AlignTop

		# paint step icon
		step = self._paintStepIcon(painter, rowdata, y, x)

		# paint type icon
		rightIconOffset = self._paintTypeIcon(painter, rowdata, y, r)

		# paint subject text
		rightTextOffset, rightTextStart = \
		    self._drawSubjectText(painter, rowdata, r, x, y, align, rightIconOffset, step)

		# paint content text
		if rowdata['content'] and not self.compact:
			content = rowdata['content'].replace('\n', ' - ').replace('  ', ' ')
			painter.drawText(x, y+16, w, 16, align, content)

		# paint author text
		painter.setPen(self.authorDarkPen if rowdata['closed'] else self.authorPen)
		painter.drawText(rightTextStart, y,
		                 rightTextOffset-2, 20,
		                 Qt.AlignRight|Qt.AlignTop,
		                 str(rowdata['author']))

		painter.restore()


	def _paintStepIcon(self, painter, rowdata, y, x):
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
		return step


	def _paintTypeIcon(self, painter, rowdata, y, r):
		noteType = rowdata['type']
		if noteType:
			painter.drawPixmap(r-16-self.extraSpaceRight, y,
		                       self._icons['type'][noteType].QPixmap)#.getQPixmap()
			rightIconOffset = 17 + self.extraSpaceRight
		else:
			rightIconOffset = 0
		painter.save()
		return rightIconOffset


	def _drawSubjectText(self, painter, rowdata, r, x, y, align, rightIconOffset, step):
		subject = rowdata['subject']
		if subject:
			subject = subject.capitalize()
		elif rowdata['step']:
			subject = rowdata['step'].capitalize()

		rightTextOffset = self.subjectFontMetrics.width(rowdata['author'])
		rightTextStart = r-rightTextOffset-rightIconOffset

		iconWidth = 20 if step=='shoot' else 18 # hack - camera icon too wide

		painter.setFont(self.subjectFont)
		painter.setPen(self.subjectPens[rowdata['closed'] or 0])

		painter.drawText(x + iconWidth, y,
	                     rightTextStart-25, 20, align,
	                     subject)

		# remove bold font, reapply color
		painter.restore()
		painter.setPen(self.subjectPens[rowdata['closed'] or 0])
		painter.save()
		return rightTextOffset, rightTextStart