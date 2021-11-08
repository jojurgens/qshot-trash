# -*- coding: utf-8-*-

__all__ = ['NoteIconDelegate', 'NoteSummaryDelegate']
import os
import qshot
from qshot.qt import QtCore, QtGui, Qt, PainterSaveRestore
from qshot.qt.QtCore import QSize
from qshot.qt.QtGui import QColor, QPen, QBrush
from qshot.qt.color import Color2
import qshot.icons2 as qicons
import qshot.config.tasks as config_tasks
import qshot.qgrid.delegates as qgrid_delegates
from qshot.entities.note import ENABLE_NOTE_STATUS
import qshot.gui.columns.icon_columns as icon_columns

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
_GRID_COLOR = (180,180,180)
_GRID_LINE_WIDTH = 0.4

class NoteIconDelegate(icon_columns.IconTextDelegate):
	extraSpace = 10
	extraSpaceLeft = 2
	extraSpaceRight = 2
	_icons = _ICONS

	def __init__(self, *args, **kwargs):
		super(NoteIconDelegate, self).__init__(*args, **kwargs)
		if not self._icons:
			self.__class__._icons = qicons.noteIcons()
		self.compact = False
		self.delegateConfig['showColumnBorders'] = True

		self._pen = QPen(QColor(*_GRID_COLOR))
		self._pen.setWidthF(_GRID_LINE_WIDTH)

	def getColors2019(self, painter, option, index, columnConfig,
	                  itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		fontColor, backgroundColor = super(NoteIconDelegate, self).getColors2019(
		                                 painter, option, index, columnConfig,
		                                 itemX, colConfigX, rowDataX, cellDataX)
		if rowDataX and rowDataX['closed']:
			fontColor = QtGui.QColor(170,170,170).toRgb()
		return fontColor, backgroundColor

	def __getColors(self, painter, option, index, cell, *x, **xx):
		columnCode = cell._columnConfig['code']
		fontColor = self.cachedColors()['fontColor']
		returnBrush = True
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
				self.__colorWhere = 1 # debug helper
				if HOVER:
					backgroundColor = self.cachedColors()['rowSelectedDark_hover']
					self.__colorWhere = 2
			else:
				backgroundColor = self.cachedColors()['rowSelected']
				self.__colorWhere = 3
				if HOVER:
					backgroundColor = self.cachedColors()['rowSelected_hover']
					self.__colorWhere = 4

		elif HOVER:
			if index.row() % 2==0:
				backgroundColor = self.cachedColors()['rowHover']
				self.__colorWhere = 5
			else:
				backgroundColor = self.cachedColors()['rowHover']
				self.__colorWhere = 6

		else:
			# default colors
			if index.row()%2==0:
				# dark/light are wrong!
				backgroundColor = self.cachedColors('brush_rowLight')  # 57
				#backgroundColor = self.cachedColors('note:rowLight')  # 57
				self.__colorWhere = 7
				returnBrush = False
			else:
				backgroundColor = self.cachedColors('brush_rowDark')  # 65
				#backgroundColor = self.cachedColors('note:rowDark')  # 65
				returnBrush = False
				self.__colorWhere = 8

		if returnBrush:
			return fontColor, backgroundColor.qbrush
		return fontColor, backgroundColor


##	def cachedColors(self, color=''):
##		import qshot.config._stupid_gui_config as config_gui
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


class NoteSummaryDelegate(NoteIconDelegate):
	def __init__(self, *args, **kwargs):
		super(NoteSummaryDelegate, self).__init__(*args, **kwargs)

		self._steps = {}
		for etype in ('Shot','Sequence','Asset','Slate'):
			self._steps[etype] = dict((x.code,x.icon.getQPixmap())
			                          for x in config_tasks.get_steps(etype, ''))
		self._steps['Version'] = self._steps['Shot']
		self._steps['Assetfile'] = self._steps['Sequence'].copy()
		self._steps['Assetfile'].update(self._steps['Shot'])
		self._steps['Take']  = [self._steps['Shot']['shoot']]
		self._steps['Slate'] = self._steps['Shot']

		if ENABLE_NOTE_STATUS:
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
			if rowDataX['closed']:
				with PainterSaveRestore(painter):
					painter.setPen(self.authorDarkPen)
					painter.drawText(x, y+16, w, 16, align, content)
			else:
				painter.drawText(x, y+16, w, 16, align, content)

		# paint author text
		with PainterSaveRestore(painter):
			painter.setPen(self.authorDarkPen
			               if rowDataX['closed'] else self.authorPen)
			painter.drawText(rightTextStart, y,
				             rightTextOffset-2, 20,
				             Qt.AlignRight|Qt.AlignTop,
				             rowDataX['author'])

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

		if ENABLE_NOTE_STATUS:
			if rowdata['status']:
				painter.drawPixmap(r-rightIconOffset-16, y,
					               self._statusIcons[rowdata['status']])
			rightIconOffset += 18
		return rightIconOffset

	def _drawSubjectText(self, painter, rowdata, r, x, y, align, rightIconOffset, step):
		subject = rowdata['subject']
		if subject:
			# Capitalize unless it's all caps already
			##if not all([x in list(u'ABCDEFGHIJKLMNOPQRSTUVWXYÆØÅ,.- ') for x in x)
			subject = subject.capitalize()
		elif rowdata['step']:
			subject = rowdata['step'].capitalize()

		if 'SEQNOTE_ON_SHOTS_HACK_2021' in rowdata:
			subject = '%s: %s' % (rowdata['SEQNOTE_ON_SHOTS_HACK_2021'], subject)
		elif 'SHOTNOTE_ON_SEQ_HACK_2021' in rowdata:
			subject = '%s: %s' % (rowdata['SHOTNOTE_ON_SEQ_HACK_2021'], subject)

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


class NoteThumbnailDelegate(qgrid_delegates.FilmStripDelegate):
	def __init__(self, *args, **kwargs):
		super(NoteThumbnailDelegate, self).__init__(*args, **kwargs)
		self._pen = QPen(QColor(*_GRID_COLOR))
		self._pen.setWidthF(_GRID_LINE_WIDTH)

##	def paint(self, painter, option, index):
##		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
##		if 'thumbnail' in rowDataX:
##			thumb = rowDataX['thumbnail']
##		else:
##			thumb = qshot.thumbnail.extract_thumbnail(rowDataX, inject=True, sql=)
##		#if thumb in ('', 'not_extracted'):
##		#	self.paintBackground(painter, option, index, colConfigX)
##		#else:
##		super(NoteThumbnailDelegate, self).paint(painter, option, index)

	def drawGrid(self, painter, option, index, colConfigX,
	             drawTopGridLine=False, drawBottomLine=False):
		with PainterSaveRestore(painter):
			painter.setPen(self._pen)
			lines = []
			rect = option.rect
			x,y,r,b = rect.x(), rect.y(), rect.right(), rect.bottom()
			#lines.append(QtCore.QLine(x, b, r, b))
			painter.drawLine(QtCore.QLine(x, b, r, b))

def _delegate_init(self, *args, **kwargs):
	super(self.__class__, self).__init__(*args, **kwargs)
	self.compact = False
	self.delegateConfig['showColumnBorders'] = True
	self._pen = QPen(QColor(*_GRID_COLOR))
	self._pen.setWidthF(_GRID_LINE_WIDTH)

def _delegate_sizeHint(self, option, index):
	item = index.internalPointer()
	if item.isGroupingRow: # This must be at beginning of all sizeHint methods
		return QtCore.QSize(1, self._groupRow_height)
	if self.compact:
		return QSize(1, 25)
	elif item.itemRowSourceData and item.itemRowSourceData['content']:
		return QSize(1, 38 + self.extraSpace)
	else:
		return QSize(1, 35)

def _delegate_drawGrid(self, painter, option, index, drawTopGridLine=False):
	if self.compact:
		return
	with PainterSaveRestore(painter):
		painter.setPen(self._pen)
		lines = []
		rect = option.rect
		x,y,r,b = rect.x(), rect.y(), rect.right(), rect.bottom()
		##lines.append(QtCore.QLine(x, b, r, b))
		painter.drawLine(QtCore.QLine(x, b, r, b))


class NoteTextDelegate(qgrid_delegates.BaseDelegate):
	def getColors2019(self, painter, option, index, columnConfig,
	                  itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		fc,bg = super(NoteTextDelegate, self).getColors2019(
		                    painter, option, index, columnConfig,
		                    itemX, colConfigX, rowDataX, cellDataX)
		if rowDataX and rowDataX['closed']:
			fc = QtGui.QColor(1,170,170).toRgb()
		return fc, bg

class NoteHtmlDelegate(qgrid_delegates.HtmlDelegate):
	pass

for cls in (NoteIconDelegate, #NoteThumbnailDelegate,
            NoteTextDelegate, NoteHtmlDelegate):
	cls.extraSpace = 10
	cls.extraSpaceLeft = 2
	cls.extraSpaceRight = 2
	if cls in (NoteTextDelegate, NoteHtmlDelegate):
		cls.__init__ = _delegate_init
	cls.sizeHint = _delegate_sizeHint
	cls.drawGrid = _delegate_drawGrid

##def _delegate_getColors2019(self, painter, option, index, columnConfig,
##                   itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
##	#itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
##	x = qgrid_delegates.BaseDelegate.getColors2019(
##	                                self, painter, option, index, columnConfig,
##	                                itemX, colConfigX, rowDataX, cellDataX)
##	fontColor, backgroundColor = x
##	if rowDataX and rowDataX['closed']:
##		fontColor = QtGui.QColor('grey').toRgb()
##	return fontColor, backgroundColor
##
##for cls in (NoteIconDelegate,
##            NoteThumbnailDelegate, NoteTextDelegate, NoteHtmlDelegate):
##	cls.getColors2019 = _delegate_getColors2019
##NoteSummaryDelegate.getColors2019 = qgrid_delegates.BaseDelegate.getColors2019