import qshot
from qshot.qt import QtGui,Qt,QtCore
import qshot.icons2 as qicons
from qshot.config._stupid_gui_config import COLORS
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.delegates as qgrid_delegates
import icon_columns

from colour import Color # path may need to be set by qshot.startup(), so import this last


class EntityTypeColumn(qgrid_columns.Column):
	_defaults = {
        'datatype': 'str',
        #'name': 'code',
        'editable': True,
	    #'hidden': True,
        #'nicename': 'Name',
        'cellDelegateClass': icon_columns.IconTextDelegate,
        #'cellContextMenu': None
    }
	_icons = {
        'Asset': qicons.shotgun.Asset,
        'Shot': qicons.shotgun.Shot,
        'Sequence': qicons.qshot.Sequence
    }
	def __init__(self, code='', nicename='', datatype='str',
	             entityTypeColumn='', **kwargs):
		##assert entityTypeColumn and isinstance(entityTypeColumn, basestring)
		super(EntityTypeColumn, self).__init__(code, nicename, datatype, **kwargs)
		self._entityTypeColumn = entityTypeColumn

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		code = rowDataX[colConfigX.code] or ''
		entry = {
			'value':   code.replace('_',' '),
			'display': code,
			'group':   code,
		    'hello':   '3d22i'}
		img = self._icons.get(rowDataX['link_type'])
		entry['pixmap'] = self.cachedPixmap(img) if img else None
		return entry


class AssetCodeColumn(qgrid_columns.Column):
	def __init__(self, *args, **kwargs):
		self._defaults = {
			'datatype': 'str',
			'name': 'code',
			'nicename': 'Name',
			#'cellDelegateClass': CurrentStepDelegate,
			#'cellContextMenu': CurrentContextMenu,
		    'html': True,
		    'wordwrap': True,
		    'editable': True,
			#'showMenuOnDoubleClick': True,
			#'width': 25,
			#'copyable': False,
			#'cellProgressBar': True
		}
		super(AssetCodeColumn, self).__init__(*args, **kwargs)

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		# Birgit's colors
		text= rowDataX['code']
		asstype = rowDataX['type'].lower()
		html = ''
		if qshot._GUI_STYLE == 'dark':
			if asstype == 'char':
				html = '<font color=%s>%s</font>' % (COLORS.asset.char, text)
			elif 'morten' in asstype or 'bakery' in asstype:
				html = '<font color=%s>%s</font>' % (COLORS.asset.prop_morten, text)
			elif 'bakery' in asstype:
				html = '<font color=%s>%s</font>' % (COLORS.asset.prop_bakery, text)
			elif asstype.startswith('prop'):
				html = '<font color=%s>%s</font>' % (COLORS.asset.prop, text)
			elif 'set' in asstype:
				html = '<font color=%s>%s</font>' % (COLORS.asset.set, text)
			elif 'vfx' in asstype:
				html = '<font color=%s>%s</font>' % ('orange', text)
			else:
				html = '<font color=lightgrey>%s</font>' % text
		else:
			if asstype == 'char':
				html = '<font color=%s>%s</font>' % ('orange', text)
			elif asstype.startswith('prop'):
				html = '<font color=%s>%s</font>' % ('green', text)
			elif 'set' in asstype:
				html = '<font color=%s>%s</font>' % ('blue', text)
			else:
				html = '<font color=lightgrey>%s</font>' % text


		#self.value_display = text
		#self.value_sort = self.value or 'zzzzzz'

		entry = {'value':   text,
		         'display': html,
		         'group':   html,
		         'sort':    text.lower(),
		         'pixmap':  None, #status[0].icon.getQPixmap() if status[0].icon else None,
		         'hello':   '23514r4r122'}
		return entry

	def validateColumn(self, widget, rowData, value):
		question = ('Are you absolutely sure that you want to rename this asset?\n'
		           'If any work has been done on it, or tasks have already been\n'
		           'added, this may cause a lot of problems.\n\n'
		           'If you\'re currently setting up a new project, or are simply \n'
		           'adding some thingamaboob that you\'ve just modelled, you\'ll\n'
		           'probably be fine. Otherwise, talk to Jo first.\n\n')
		qmsg = QtGui.QMessageBox
		reply = qmsg.question(widget, 'Edit name', question,
		                      qmsg.Ok | qmsg.Cancel, qmsg.Ok)
		if reply==qmsg.Cancel:
			return False, None, ''
		return True, value, ''


COLORSTYLE = 3
class PriorityDelegate(qgrid_delegates.BaseDelegate):

	def __init__(self, *args, **kwargs):
		super(PriorityDelegate, self).__init__(*args, **kwargs)

		self._colors = {
		    'darkGrey': QtGui.QColor('darkgrey'),
		    'orange':   QtGui.QColor('orange'),
		    'black':    QtGui.QColor(1,1,1),
		    'yellow':   QtGui.QColor('yellow'),
		    'orange':   QtGui.QColor('orange'),
		    'grey200':  QtGui.QColor(200,200,200),
		    'darkGrey': QtGui.QColor('darkgrey')
		}

##	_colorRange = []
##	def defineColors(self):
##		self._grey = QtGui.QColor(150,150,150)
##		from colour import Color
##
##		start = Color("yellow")
##		middle = Color('orange')
##		end = Color('darkgrey')
##		##colorRange = list(start.range_to(middle,20))
##		##colorRange.extend(list(middle.range_to(end,81)))
##
##		colorRange = list(start.range_to(end,101))
##
##		for c in colorRange:
##			self._colorRange.append(c.get_hex())

##	# Trying out a few different alternatives for colors here...
##	if COLORSTYLE==1:
##		def getColors2019(self, painter, option, index, columnConfig,
##	                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
##			fontColor, bgColor = qgrid_delegates.BaseDelegate.getColors(self, painter, option, index, data)
##
##			if not self._colorRange:
##				self.defineColors()
##
##			if int(cellDataX['value']) > 100:
##				priorityColor = self._grey
##			else:
##				try:
##					priorityColor = self._colorRange[int(cellDataX['value'])]
##				except:
##					priorityColor = self._colorRange[0]
##
##			fontColor = QtGui.QColor(priorityColor)
##			return fontColor, bgColor
##
##	if COLORSTYLE==2:
##		def getColors2019(self, painter, option, index, columnConfig,
##	                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
##			PriorityDelegate._colorRange = []
##			fontColor, bgColor = qgrid_delegates.BaseDelegate.getColors2019(self, painter, option, index, columnConfig,
##			                                                                itemX, colConfigX, rowDataX, cellDataX)
##			data = data or index.internalPointer().itemData[index.column()]
##			if not self._colorRange:
##				self.defineColors()
##			prio = int(cellDataX['value'])
##			if prio < 11:
##				start = Color("yellow")
##				end = Color('orange')
##				colorRange = list(start.range_to(end,11))
##				return  QtGui.QColor(33,33,33), QtGui.QColor(colorRange[prio].get_hex())
##			else:
##				priorityColor = self._colorRange[int(cellDataX['value'])]
##				return QtGui.QColor(priorityColor), bgColor
##
##	if COLORSTYLE == 3:
	def getColors2019(self, painter, option, index, columnConfig,
                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		PriorityDelegate._colorRange = []
		fontColor, bgColor = qgrid_delegates.BaseDelegate.getColors2019(self, painter, option, index, columnConfig,
	                                                                    itemX, colConfigX, rowDataX, cellDataX)
		prio = 666 if cellDataX['value'] is None else cellDataX['value']

		if prio < 1:
			return  self._colors['darkGrey'], bgColor
		elif prio < 4:
			return  self._colors['black'], self._colors['orange']
		elif prio < 16:
##			start = self._colors['yellow']
##			end = self._colors['orange']
##			colorRange = list(start.range_to(end,10))
			return  self._colors['yellow'], bgColor#QtGui.QColor(colorRange[prio].get_hex())
##		elif prio < 20:
##			return  QtGui.QColor('yellow'), bgColor
		elif prio < 31:
			return  self._colors['orange'], bgColor
		elif prio < 60:
			return  self._colors['grey200'], bgColor
		else:
			return  QtGui.QColor('darkgrey'), bgColor

##	if COLORSTYLE == 4:
##		def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
##			PriorityDelegate._colorRange = []
##			fontColor, bgColor = qgrid_delegates.BaseDelegate.getColors2019(self, painter, option, index, columnConfig,
##			                                                                itemX, colConfigX, rowDataX, cellDataX)
##			#if not self._colorRange:
##			self.defineColors()
##			prio = int(cellDataX['value'])
##			if prio < 11:
##				start = Color("yellow")
##				end = Color('orange')
##				colorRange = list(start.range_to(end,10))
##				return  QtGui.QColor('red'), bgColor#QtGui.QColor(colorRange[prio].get_hex())
##			elif prio < 20:
##				return  QtGui.QColor('yellow'), bgColor
##			elif prio < 30:
##				return  QtGui.QColor('orange'), bgColor
##			elif prio < 60:
##				return  fontColor, bgColor
##			else:
##				return  QtGui.QColor('grey'), bgColor
##
##		if int(cellDataX['value']) > 100:
##			priorityColor = self._grey
##		elif int(cellDataX['value']) < 20:
##			priorityColor = self._colorRange[int(cellDataX['value'])]
##			return  QtGui.QColor(33,33,33), QtGui.QColor(priorityColor)
##		else:
##			try:
##				priorityColor = self._colorRange[int(cellDataX['value'])]
##			except:
##				priorityColor = self._colorRange[0]
##		# return  QtGui.QColor(33,33,33), QtGui.QColor(priorityColor)
##		fontColor = QtGui.QColor(priorityColor)
##		return QtGui.QColor(priorityColor), bgColor


class ShotNameDelegate(qgrid_delegates.BaseDelegate):
	_colorRange = {}
	_cachedColors3 = {
		'lightgrey': QtGui.QColor(160, 160, 160).toRgb(),
		'grey': QtGui.QColor('grey').toRgb(),
		'text': QtGui.QColor(*COLORS['text']).toRgb()
	}

	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		painter.save()

		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		self.paintBackground(painter, option, index, colConfigX)

		font = QtGui.QFont()
		font.setBold(True)
		painter.setFont(font)

		# Solan 3 had the concept of SubShots, where one shot could be parented to another
		# We used to have a lot of code here for counting the different types of shots
		# Last seen in bd5a4d25e8f8102cc154e3ac053fc2ddb7ee09a3

		#if rowDataX['status'] == 'omt':
		fontColor = (self._cachedColors3['lightgrey'] if rowDataX['status'] == 'omt'
					 else self._cachedColors3['text'])
		#else:
		#	fontColor = self._cachedColors3['text']
		painter.setPen(fontColor)

		r = option.rect
		painter.drawText(r.x()+3,
				         r.y() + 2,
				         r.width() - 6,
				         r.height() - 2,
				         Qt.AlignLeft | Qt.AlignTop,
				         cellDataX['display'])

		if rowDataX['status'] == 'omt':
			extraText = 'omitted'
		else:
			painter.restore()
			fontColor = self._cachedColors3['grey']
			painter.setPen(fontColor)
			extraText = 'omitted'
			extraText = '%s fr' % rowDataX['cut_duration']

		painter.drawText(r.x() + 6,
						 r.y() + 20,
						 r.width() - 6,
						 r.height() - 2,
						 Qt.AlignLeft | Qt.AlignTop,
						 extraText)
		if rowDataX['status'] == 'omt':
			painter.restore()
		self.drawGrid(painter, option, index, colConfigX)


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
##			noteIcon = qicons.qshot.note_yellow_10.getQPixmap()
##		else:
##			noteIcon = qicons.qshot.note_10.getQPixmap()
##		painter.drawPixmap((r.x()+5),
##		                   option.rect.y()+23, noteIcon)
##
##		note_count

class NoteCountDelegate(qgrid_delegates.BaseDelegate):
	def paint(self, painter, option, index):
		super(NoteCountDelegate, self).paint(painter, option, index)
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		noteCount = rowDataX.get('note_count')
		if noteCount and cellDataX['pixmap'] is not None:
			pos = (option.rect.x() + option.rect.width() / 2) - 4
			painter.drawPixmap(pos, option.rect.y()+3, cellDataX['pixmap'])


class NoteCountColumn(qgrid_columns.Column):
	_defaults = {
        'datatype': 'str',
        'align': 'right',
        'editable': True,
        'cellDelegateClass': NoteCountDelegate,
    }
	_icons = {
        'Asset': qicons.shotgun.Asset,
        'Shot': qicons.shotgun.Shot,
        'Sequence': qicons.qshot.Sequence
    }
	def __init__(self, code='', nicename='', **kwargs):
		super(NoteCountColumn, self).__init__(code, nicename, datatype='str', **kwargs)

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		if 'note_count' not in rowDataX:
			if rowDataX['_note_count']:
				noteCount = rowDataX['note_count'] = eval(rowDataX['_note_count'])
			else:
				noteCount = rowDataX['note_count'] = {}
		else:
			noteCount = rowDataX['note_count']

		if noteCount and noteCount['open']:
			if noteCount['open_todo']:
				noteIcon = qicons.qshot.note_yellow_10.getQPixmap()
			else:
				noteIcon = qicons.qshot.note_10.getQPixmap()

			return {
			    'value':  noteCount,
			    'sort':   noteCount['open'],
			    'display': '{open}'.format(**noteCount),
			    'hello':   '2e22e',
			    'pixmap': noteIcon,

			}
		else:
			return qgrid_columns.EMPTY_CELL

	def serializeColumnValue(self, rowData):
		values = self.dataSetter(None, None, None, rowData)
		if values is qgrid_columns.EMPTY_CELL:
			return 0
		else:
			return values['value']['open']