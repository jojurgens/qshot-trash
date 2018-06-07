import qshot
from qshot.qt import QtGui,Qt,QtCore
import qshot.icons2 as qicons
from qshot.configg.gui import COLORS
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.delegates as qgrid_delegates
import icon_columns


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
		if qshot.core.SCHEME == 'dark':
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


class PriorityDelegate(qgrid_delegates.BaseDelegate):
	_colorRange = []
	def defineColors(self):
		self._grey = QtGui.QColor(150,150,150)
		try:
			from colour import Color
		except:
			import sys
			sys.path.append(qshot.ROOT_EXTERNAL)
			try:
				from colour import Color
			except:
				self._colorRange.append(QtGui.QColor('pink'))
		red = Color("yellow")
		colorRange = list(red.range_to(Color("brown"),101))
		for c in colorRange:
			self._colorRange.append(c.get_hex())

	def getColors2019(self, painter, option, index, columnConfig,
	                  itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		PriorityDelegate._colorRange = []
		fontColor, bgColor = qgrid_delegates.BaseDelegate.getColors2019(
		                              self, painter, option, index, columnConfig)
		#if not self._colorRange:
		self.defineColors()

		if int(cellDataX['value']) > 100:
			priorityColor = self._grey
		else:
			try:
				priorityColor = self._colorRange[int(cellDataX['value'])]
			except:
				priorityColor = self._colorRange[0]

		fontColor = QtGui.QColor(priorityColor)
		return fontColor, bgColor


class ShotNameDelegate(qgrid_delegates.BaseDelegate):
	_colorRange = {}
	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		painter.save()

		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		self.paintBackground(painter, option, index, colConfigX)

		font = QtGui.QFont()
		font.setBold(True)
		painter.setFont(font)

		is_parent, is_child, suffix = False, False, ''
		if rowDataX['_cache_parent_child']:
			if rowDataX['parent_id']:
				is_child = True
				suffix = ' (subshot)'
				fontColor = QtGui.QColor('pink')
			else:
				is_parent = True
				suffix = ' (parent)'
				fontColor = QtGui.QColor('orange')
		else:
			fontColor = QtGui.QColor(*COLORS['text'])
		#fontColor = QtGui.QColor(235,235,235)
		painter.setPen(fontColor.toRgb())

		r = option.rect

		painter.drawText(r.x()+3,
				         r.y() + 2,
				         r.width() - 6,
				         r.height() - 2,
				         Qt.AlignLeft | Qt.AlignTop,
				         cellDataX['display']+suffix)

		painter.restore()

		if is_parent or is_child:
			import json
			parentchild = json.loads(rowDataX['_cache_parent_child'])
			parent_name = parentchild['parent']['code']
			child_names = [x['code'] for x in parentchild['children']]
			text = 'Parent: %s\nSubshots: %s' % (parent_name, ', '.join(child_names))
			fontColor = QtGui.QColor('grey')
			painter.setPen(fontColor.toRgb())

			painter.drawText(r.x() + 6,
				             r.y() + 20,
				             r.width() - 6,
				             r.height() - 2,
				             Qt.AlignLeft | Qt.AlignTop,
				             text)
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
##			note_icon = qicons.qshot.note_yellow_10.getQPixmap()
##		else:
##			note_icon = qicons.qshot.note_10.getQPixmap()
##		painter.drawPixmap((r.x()+5),
##		                   option.rect.y()+23, note_icon)
##
##		note_count
