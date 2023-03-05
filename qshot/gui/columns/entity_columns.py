import qshot
from qshot import qgrid
from qshot.qt import QtGui,Qt,QtCore
import qshot.icons2 as qicons
from qshot.config._stupid_gui_config import COLORS
import qshot.sql.helpers as sqh
import icon_columns

from colour import Color # path may need to be set by qshot.startup(), so import this last


class EntityTypeColumn(qgrid.columns.Column):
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


class AssetCodeColumn(qgrid.columns.Column):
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


class PriorityDelegate(qgrid.delegates.BaseDelegate):
	# 2022-02: Removed a lot of trash, alternative color schemes etc
	# last seen in 2d18aaac22aeb00819714bf9ff45d0f5867753a8
	# deleted a lot of alternative color schemes - git 812a9c9db1e3fb9bef7be158582a21be42a46010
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

	def getColors2019(self, painter, option, index, columnConfig,
                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		fontColor, bgColor = qgrid.delegates.BaseDelegate.getColors2019(self, painter, option, index, columnConfig,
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
			return  self._colors['yellow'], bgColor
		elif prio < 31:
			return  self._colors['orange'], bgColor
		elif prio < 60:
			return  self._colors['grey200'], bgColor
		else:
			return  QtGui.QColor('darkgrey'), bgColor


class ShotNameDelegate(qgrid.delegates.BaseDelegate):
	# deleted a lot of different attemots at color stuff here - 00af568949435f5932caf68ba86f6d48efe4788b
	_cachedColors3 = {
		'lightgrey': QtGui.QColor(160, 160, 160).toRgb(),
		'grey': QtGui.QColor('grey').toRgb(),
		'text': QtGui.QColor('lightblue').toRgb() # qtstyle conflict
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

		fontColor = (self._cachedColors3['lightgrey'] if rowDataX['status'] == 'omt'
					 else self._cachedColors3['text'])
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

class NoteCountDelegate(qgrid.delegates.BaseDelegate):
	def paint(self, painter, option, index):
		super(NoteCountDelegate, self).paint(painter, option, index)
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		noteCount = rowDataX.get('note_count')
		if noteCount and cellDataX['pixmap'] is not None:
			pos = (option.rect.x() + option.rect.width() / 2) - 4
			painter.drawPixmap(pos, option.rect.y()+3, cellDataX['pixmap'])


class NoteCountColumn(qgrid.columns.Column):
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
				noteCount = rowDataX['note_count'] =\
					sqh.json_decode(rowDataX['_note_count'],
									force_json=True)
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
			return qgrid.columns.EMPTY_CELL

	def serializeColumnValue(self, rowData):
		values = self.dataSetter(None, None, None, rowData)
		if values is qgrid.columns.EMPTY_CELL:
			return 0
		else:
			return values['value']['open']