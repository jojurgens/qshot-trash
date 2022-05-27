from __future__ import absolute_import
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot import qgrid
import qshot.gui.columns.icon_columns as icon_columns


class ColumnConfig(qgrid.columns.ColumnConfig):
	def __init__(self, project, gridConfig):
		dayColumn = {
		    'dataSetter': self.daySetter,
		    'cellDelegateClass': DayDelegate,
			'toolTipSetter2019': self._dayToolTipSetter,
			'singleClick': True
		}
		self._columns_config = [
		    #('shittyRowHeightHack',' ',                 'filmstrip', False, {'hidden': False, 'width':50}),
			#('icon',               '',                     'icon',  False,  {}),
		    IconColum(),
			('id',                 '',                     'id',    False,  {'hidden': True}),
			('source',             ' ',                    'str',   False,  {'hidden': True}),
			('title',              'Project/Activity',     'str',   True,   {'html': True, 'dataSetter': self.titleDataSetter, 'wordwrap': True}),
			('mon',                'Mon',                  'float', True,   dayColumn),
			('tue',                'Tue',                  'float', True,   dayColumn),
			('wed',                'Wed',                  'float', True,   dayColumn),
			('thu',                'Thu',                  'float', True,   dayColumn),
			('fri',                'Fri',                  'float', True,   dayColumn),
			('sat',                'Sat',                  'float', True,   dayColumn),
			('sun',                'Sun',                  'float', True,   dayColumn),
			('total',              'Total',                'float', False,  {'dataSetter': self._sumRow,
		                                                                     'cellDelegateClass': DayDelegate}),
			('empty_spacer_hack',  ' ',                    'float', True,   {'dataSetter': self._emptySpacerHack}),

			('activity_label'    , 'activity\nlabel',       'str',  False,  {}),
			('activity_name'     , 'activity\nname',        'str',   False,  {'wordwrap': True, 'html': True}),
			('activity_number'   , 'activity\nnumber',         'str',   False,  {'wordwrap': True, 'html': True}),
			('activity_type'     , 'activity\ntype',            'int',   False,  {}),
			('hours'             , '',                     'float', False,  {}),


			('month',              '',                     'int',   True,   {'hidden': False}),
			('year',               '',                     'int',   True,   {'hidden': True}),
			('status',             '',                     'str',   False,  {}),
			('username',           'User',                 'str',   False,  {}),
			('project_id',         'Prj Id',               'int',   False,  {'hidden': True}),

			('sheet_activity_id',  '',                     'int',   False,  {'hidden': True}),
			('sheet_employee_id',  '',                     'int',   False,  {'hidden': True}),
		]

		self._columns_config.extend([
			('code', '', 'str', False, {'wordwrap': True }),#{'dataSetter': self.code_dataSetter}),
			('  ', '', 'str', True, {})
		])
		for col in self._columns_config:
			if (isinstance(col, tuple)
			    and col[0] not in ('shittyRowHeightHack', 'title', 'total',
			                       'mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')):
				col[-1]['hidden'] = True

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
				'code': 137,
				'fm_activity_id': 60,
				'fm_category_label': 51,
				'hrs_activity_label': 67,
				'hrs_activity_name': 67,
				'title': 188},
		    'columns_hide': [],
		    'tooltips': {}
		}
		self.do_that_thing()

	def _emptySpacerHack(self, x, xx, colConfigX, rowDataX):
		return {'value': '', 'display': ''}

	def daySetter(self, x, xx, colConfigX, rowDataX):
		day = rowDataX['days'].get(colConfigX.code)
		if not day:
			return {'value': 0, 'display': ''}
		if day.get('placeholder'):
			return {
			    'value': 0,
			    'display': '-' if rowDataX['source']=='qore' else ''
			}
		return {
		    'value': day['hours'],
		    'display': _formatFloat(day['hours'])
		}

	def _sumRow(self, x, xx, colConfigX, rowDataX):
		total = sum([(day.get('hours') or 0)
		             for day in rowDataX['days'].values()])
		return {
		    'value': total,
		    'display': _formatFloat(total, '0')
		}

	def _dayToolTipSetter(self, item, colConfigX, rowDataX, cellDataX):
		from qshot.entities.qclock.page import scratch
		#reload(scratch)
		return scratch.dayTooltipSetter(self, item, colConfigX, rowDataX, cellDataX)
	"""
		day = rowDataX['days'].get(colConfigX.code)
		commentstr = id = daystr = 'na'
		if day:
			if day.get('placeholder'):
				daystr = 'placeholder'
				commentstr, id = '', ''
			else:
				daystr = day['dt.dt.date'].strftime('%A, %B %d')
				commentstr = '<br><i>%s</i><br>' % day['comment']  if rowDataX.get('comment') else ''
				id = day['id']

		html = (u'<b>{activity_label}</b><br>'
	            u'{projectname}<br>'
	            u'{day} ({id})'
	            u'{commentstr}'
	            .format(day=daystr, id=id, commentstr=commentstr,
	                    activity_label = rowDataX['activity_label'],
	                    projectname    = (rowDataX['qshot_project'].get('code')
	                                      or rowDataX['fm_project'].get('name'))
	                    ))
	return html"""

	def titleDataSetter(self, x, xx, colConfigX, rowDataX):
		prname = (rowDataX['qshot_project'].get('name')
		          or rowDataX['fm_project'].get('name'))
		html = (u'<b><font color=lightblue>{activity_label}</font></b><br>'
				u'<font color=lightgrey>{prname}</font><br>'
				.format(prname=prname, **rowDataX))
		return {
		    'value': rowDataX['activity_label'],
		    'display': html,
		    'group': prname
		}

def _formatFloat(value, zero=''):
	if not value:
		return zero
	else:
		decimal = str(value).split('.')[1]
		if len(decimal)==1 and decimal=='0':
			valuestr = str(int(value))
		else:
			valuestr = str(value)
	return valuestr

class DayDelegate(qgrid.delegates.BaseDelegate):

	def __init__(self, *args, **kwargs):
		super(DayDelegate, self).__init__(*args, **kwargs)

		self._colors = {
		    'darkGrey': QtGui.QColor('darkgrey'),
		    'black': QtGui.QColor('black'),
		    'green': QtGui.QColor('pink'),
		    'orange':   QtGui.QColor('orange'),
		    'black':    QtGui.QColor(1,1,1),
		    'darkgreen':   QtGui.QColor(40, 100, 40),
		    'orange':   QtGui.QColor('orange'),
		    'grey200':  QtGui.QColor(200,200,200),
		    'darkGrey': QtGui.QColor('darkgrey')
		}

	# highlight current day
	##def getColors2019(self, painter, option, index, columnConfig,
    ##                 itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
	##	fontColor, bgColor = qgrid.delegates.BaseDelegate.getColors2019(self, painter, option, index, columnConfig,
	##                                                                    itemX, colConfigX, rowDataX, cellDataX)
	##	if columnConfig.code=='wed':
	##		bgColor = self._colors['darkgreen']
	##	return fontColor, bgColor

	def paintText2019(self, painter, option, index, colConfigX, rowDataX, cellDataX,
				  fontColor, marginLeft=0, marginRight=0,
				  horizontalAlign=None, verticalAlign=Qt.AlignTop):
		return qgrid.delegates.BaseDelegate.paintText2019(self, # super
			painter, option, index, colConfigX, rowDataX, cellDataX,
			fontColor, marginLeft=2, marginRight=3,
			horizontalAlign=Qt.AlignRight, verticalAlign=Qt.AlignVCenter)

	def sizeHint(self, option, index):
		if index.internalPointer().isGroupingRow: # This must be at beginning of all sizeHint methods
			return QtCore.QSize(1, self._groupRow_height)
		return QtCore.QSize(1, 40) # self.delegateConfig['delegateRowHeight']


class IconColum(qgrid.columns.Column):
	_pixmaps = {}
	iconSize  = 20

	def __init__(self, *args, **kwargs):
		self._defaults = {
			'nicename':    ' ',
		    'width': 30,
			'cellDelegateClass': IconDelegate, #icon_columns.IconTextDelegate_scaleIcon
		}
		super(IconColum, self).__init__(*args, **kwargs)

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		icon = rowDataX['icon']
		if icon:
			if icon not in self._pixmaps:
				pixmap = icon.QPixmap.scaled(self.iconSize , self.iconSize ,
					                         Qt.IgnoreAspectRatio,Qt.SmoothTransformation)
				self._pixmaps[icon] = pixmap
			else:
				pixmap = self._pixmaps[icon]
		else:
			pixmap = None

		entry = {
		    'value':   '',
		    'display':  '',
		    'pixmap':  pixmap,
		    'hello':   '1s2qs2eed'}
		return entry

class IconDelegate(icon_columns.IconTextDelegate):

	def _doPaint(self, painter, icon, value, x, y, width, height, iconPos, textPos,
		              itemX, colConfigX, rowDataX, cellDataX, drawText=True, rect=None):
		if width <= self.narrowColumn_iconOnly:
			icon = cellDataX.get('pixmap_big', cellDataX.get('pixmap'))
			if icon:
				# Show icon in middle of volumn
				iconPos = (x + (width - icon.rect().width()) / 2, y + 2)
				if self.narrowColumn_textBelow:
					textPos = (x+2, y + icon.rect().height() + 2)
				else:
					drawText = False
			else:
				textPos = iconPos

		if icon:
			painter.drawPixmap(iconPos[0], iconPos[1], icon)
		if drawText:
			painter.drawText(textPos[0], textPos[1], width-2, height-2,
							 Qt.AlignLeft | Qt.AlignTop, value)
		painter.restore()