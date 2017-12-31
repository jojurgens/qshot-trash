# -*- coding: utf-8-*-

__all__ = ['NoteRowDelegate', 'NoteSummaryDelegate']
import os
import qshot
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.QtCore import QSize
from qshot.qt.QtGui import QColor, QPen, QBrush
from qshot.qt.color import Color2
import qshot.icons2 as qicons
import qshot.config_tasks as config_tasks
import qshot.configg.gui as config_gui


if qshot.QSHOT_3:
	import qshot.entities.qgrid_entities as qgrid_entities
	import qshot.qgrid2.delegates_filmstrip as filmstrip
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
    #'status': [
    #    #('unread', 'Unread',      qicons.shotgun.rdy),
    #    ('ready',   'Ready',        qicons.shotgun.rdy),
    #    ('ip',     'In Progress', qicons.shotgun.ip),
    #    ('rev',    'To Approval', qicons.shotgun.rev),
    #    ('apr',    'Approved',    qicons.shotgun.apr),
    #    ('apr',    'Rejected',    qicons.shotgun.rej),
    #    ('closed', 'Closed',      qicons.shotgun.omt)
    #]
}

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
			icon_status = icon_status.get(note['status'])

		self.compact = False
		self.delegateConfig['showColumnBorders'] = True

		self._pen = QPen(QColor(100,100,100))
		self._pen.setWidthF(0.4)


	def sizeHint(self, option, index):
		#requiredHeight = 35 * self.parent().model().rowCount() - 2
		#if self.parent().height() < requiredHeight:
		#	return QSize(1, 18)
		item = index.internalPointer()
		if self.compact:
			return QSize(1, 25)
		elif item._sourceData_ and item._sourceData_['content']:
			return QSize(1, 38 + self.extraSpace)
		else:
			return QSize(1, 35)


	def drawGrid(self, painter, option, index, drawTopGridLine=False):
		if self.compact:
			return
		with PainterSaveRestore(painter):
			#painter.setBrush(Qt.NoBrush)
			x=100
			painter.setPen(self._pen)

			lines = []
			rect = option.rect
			x,y,r,b = rect.x(), rect.y(), rect.right(), rect.bottom()
			#lines.append(QtCore.QLine(x, b, r, b))

			painter.drawLine(QtCore.QLine(x, b, r, b))


	def getColors(self, painter, option, index, cell, *x, **xx):
		columnCode = cell._columnConfig['code']
		fontColor = self.cachedColors()['fontColor']

		if cell.highlighted:
			backgroundBrush = QBrush(QColor(*cell.highlight_color))
			return fontColor, backgroundBrush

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

##	def cachedColors(self, color=''):
##		gridColors = config_gui.look['colors']['grid_note']
##		if not hasattr(self, '_cach2edColors'):
##			self._cachedColors = {
##			    'rowSelected':     Color2(gridColors['rowSelected']),
##			    'rowHover':        Color2(gridColors['rowHover']),
##			    'fontColor':       Color2(gridColors['text']).qcolor.toRgb(),
##			    'font_QColor':     Color2(gridColors['text']).qcolor,
##
##			    'rowLight': Color2(gridColors['rowLight']),
##			    'rowDark':  Color2(gridColors['rowDark']),
##
##			    'brush_rowLight': QBrush(QColor(*gridColors['rowLight'])),
##			    'brush_rowDark':  QBrush(QColor(*gridColors['rowDark'])),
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
##			    'textDimmed':       QColor(175,175,175),
##			    'veryDimmed':       QColor(140,140,140)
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


class PainterSaveRestore():
	_state = False
	def __init__(self, painter):
		self.painter = painter

	def __enter__(self):
		if PainterSaveRestore._state:
			print Exception('Painter already saved')
		PainterSaveRestore._state = True
		self.painter.save()

	def __exit__(self, *args):
		if not PainterSaveRestore._state:
			print Exception('Painter already restored')
		PainterSaveRestore._state = False
		self.painter.restore()


from qshot import config_tasks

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

		self._statusIcons = dict((x.code, x.icon.QPixmap)
		                         for x in config_tasks.get_statuses('Note', ''))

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
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		self.paintBackground(painter, option, index, colConfigX)

		rect = option.rect
		x,y,w,r,b = rect.x(), rect.y(), rect.width(), rect.right(), rect.bottom()

		x += 3 + self.extraSpaceLeft
		y += 3
		if self.extraSpace and not self.compact:
			y += (self.extraSpace / 2)

		align = Qt.AlignLeft|Qt.AlignTop

		# paint step icon
		step = self._paintStepIcon(painter, rowDataX, y, x)

		# paint type icon
		rightIconOffset = self._paintTypeIcon(painter, rowDataX, y, r)

		# paint subject text
		rightTextOffset, rightTextStart = \
		    self._drawSubjectText(painter, rowDataX, r, x, y, align, rightIconOffset, step)

		# paint content text
		if rowDataX['content'] and not self.compact:
			content = rowDataX['content'].replace('\n', ' - ').replace('  ', ' ')
			painter.drawText(x, y+16, w, 16, align, content)

		# paint author text
		with PainterSaveRestore(painter):
			painter.setPen(self.authorDarkPen
			               if rowDataX['closed'] else self.authorPen)
			painter.drawText(rightTextStart, y,
				             rightTextOffset-2, 20,
				             Qt.AlignRight|Qt.AlignTop,
				             rowDataX['author'])
		return

##		#if rowdata['status']!='rdy':
##		#	step = self._paintStatusIcon(painter, rowdata, rightTextStart-20, x)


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

		if rowdata['status']:
			painter.drawPixmap(r-rightIconOffset-16, y,
				               self._statusIcons[rowdata['status']])
		rightIconOffset += 18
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

		with PainterSaveRestore(painter):
			painter.setFont(self.subjectFont)
			painter.setPen(self.subjectPens[rowdata['closed'] or 0])

			painter.drawText(x + iconWidth, y,
				             rightTextStart-25, 20, align,
				             subject)
		return rightTextOffset, rightTextStart


class NoteThumbnailDelegate(filmstrip.FilmStripDelegate):
	def __init__(self, *args, **kwargs):
		super(NoteThumbnailDelegate, self).__init__(*args, **kwargs)
		self._pen = QPen(QColor(100,100,100))
		self._pen.setWidthF(0.4)

	def drawGrid(self, painter, option, index, colConfigX,
	             drawTopGridLine=False, drawBottomLine=False):
		with PainterSaveRestore(painter):
			painter.setPen(self._pen)

			lines = []
			rect = option.rect
			x,y,r,b = rect.x(), rect.y(), rect.right(), rect.bottom()
			#lines.append(QtCore.QLine(x, b, r, b))

			painter.drawLine(QtCore.QLine(x, b, r, b))