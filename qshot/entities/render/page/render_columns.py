import time
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.color import Color2
from qshot.loggers2 import getLogger
import qshot.qgrid2 as qgrid
import qshot.icons2 as qicons
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.formatters as qgrid_formatters
import qshot.gui.columns.icon_columns as icon_columns
import qshot.loggers2 as loggers

_LOGNAME = 'qshot.entities.user.page.user_columns'

STATUS_ROWCOLORS = {
    'bg': {
        'complete': Color2([206, 219, 244]),
        'failed':   Color2([255, 216, 216]),
        'killed':   Color2([230, 220, 200]),
        'dying':    Color2([245, 235, 215]),
        'badlogin': Color2([255, 220, 220]),
        'running':  Color2([200, 251,  180]), # qshot color
        'failing':  Color2([225, 160, 122]),
        'blocked':  Color2([255, 255, 200]),
        'pending':  Color2([220, 220, 220]),
        'deleted': Color2([135, 135, 135])
    },
    'fg': {
        'complete':  Color2([  0,   0, 255]),
        'failed':    Color2([255,   0,   0]),
        'killed':    Color2([  0,   0,   0]),
        'dying':     Color2([ 25,  25,  25]),
        'badlogin':  Color2([  0,   0,   0]),
        'running':   Color2([  0, 178,   0]),
        'pending':   Color2([128, 128, 128]),
        'blocked':   Color2([255, 255,   0]),
        'suspended': Color2([255, 255,   0]),
        'failing':   Color2([225, 140, 105]),
    }
}
# Original Qube 6 colors
"""
jobStatusColors = {
    'bg': {
        'complete': wx.Color(216,229,254),
        'failed': wx.Color(255,216,216),
        'killed': wx.Color(230,220,200),
        'dying': wx.Color(245,235,215),
        'badlogin': wx.Color(255,220,220),
        'running': wx.Color(216,255,216),
        'failing': wx.Color(225,160,122),
        'blocked': wx.Color(255,255,200),
        'pending': wx.Color(255,255,255),
    },
    'fg': {
        'complete': wx.Color(0,0,255),
        'failed': wx.Color(255,0,0),
        'killed': wx.Color(0,0,0),
        'dying': wx.Color(25,25,25),
        'badlogin': wx.Color(0,0,0),
        'running': wx.Color(0,178,0),
        'pending': wx.Color(128,128,128),
        'blocked': wx.Color(255,255,0),
        'suspended': wx.Color(255,255,0),
        'failing': wx.Color(225,140,105),
    }
}
"""
QUBE_ICONS = {
    'running':   qicons.balls.green.QPixmap,
    'blocked':   qicons.balls.yellow.QPixmap,
    'complete':  qicons.balls.darkblue.QPixmap,
    'pending':   qicons.balls.white.QPixmap,
    'suspended': qicons.balls.yellow.QPixmap,
    'failed':    qicons.balls.red.QPixmap,
    'killed':    qicons.balls.brown.QPixmap,
    'waiting':   qicons.balls.white.QPixmap,
    'unknown':   qicons.balls.greyDark.QPixmap,
    'warning':   qicons.balls.greyDark.QPixmap,
    'badlogin':  qicons.balls.greyDark.QPixmap,
    'ignored':   qicons.balls.greyDark.QPixmap,
    'deleted':   qicons.balls.greyDark.QPixmap
}

class QubeStatusDelegate(qgrid.BaseDelegate):
	def __init__(self, *args, **kwargs):
		super(QubeStatusDelegate, self).__init__(*args, **kwargs)
		self._icons = QUBE_ICONS

	def paint(self, painter, option, index):
		#import qshot.entities.render.page.SCURVY as SCURVY
		painter.save()
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		fontColor, backgroundColor = \
		    self.getColors2019(painter, option, index, colConfigX)

		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		self.paintBackground(painter, option, index, colConfigX)
		r = option.rect

		status = cellDataX['value']
		if status:
			pixmap = self._icons.get(status,None)
			if pixmap:
				if r.width() > 49:
					painter.drawPixmap((option.rect.left() + 2),
					                   option.rect.y()+2, pixmap)
				else:
					painter.drawPixmap((option.rect.left() + 10),
					                   option.rect.y()+2, pixmap)

		painter.setPen(fontColor.toRgb())

		value = cellDataX['display']

		if r.width() > 49:#hack
			painter.drawText(r.x() + 22,
		                     r.y() + 2,
		                     r.width() - 6,
		                     r.height() - 2,
		                     Qt.AlignLeft | Qt.AlignTop,
			                 cellDataX['display'].capitalize())
		elif r.height() > 30 and r.width() > 30:
			painter.drawText(r.x() + 2,
		                     r.y() + 20,
		                     r.width() - 6,
		                     r.height() - 2,
		                     Qt.AlignLeft | Qt.AlignTop,
		                     cellDataX['display'].capitalize())
		painter.restore()
		self.drawGrid(painter, option, index, colConfigX)



class QubeTextDelegate(qgrid.BaseDelegate):

	def getColors2019(self, painter, option, index, columnConfig,
	                  itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		args = locals().copy(); args.pop('self')
		fontColor, backgroundColor = \
		    qgrid.BaseDelegate.getColors2019(self, **args)

		colname = columnConfig.code
		customBgColor = False
		if colname in ('waiting', 'fucked', 'running', 'complete', 'chunks'):
			backgroundColor = Color2([47, 63, 63])
			customBgColor = True
		elif colname in ('cpu_hours','work_avg'):
			backgroundColor = Color2([78, 69, 92])

			customBgColor = True
		elif colname in ('week', 'timesubmit', 'timestart', 'timecomplete'):
			#backgroundColor = Color2([61, 89, 170])
			backgroundColor = Color2([55, 66, 99])
			customBgColor = True

		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		status = rowDataX['status']

		if status in ('deleted', 'ignored'):# and colname=='name':
			fontColor = STATUS_ROWCOLORS['bg']['deleted'].qcolor
		elif status:
			fontColor = STATUS_ROWCOLORS['bg'][status].qcolor

		# The original row hover/selected color code is horribly messy.
		# Testing a little i this method to try to clean it up a bit
		HOVER = (option.state & QtGui.QStyle.State_MouseOver)
		if customBgColor:

			# selected row
			hey = 0
			if option.state & QtGui.QStyle.State_Selected:
				if index.row() % 2==0:
					hey = 'A selected hsv(0, 30, 30)'
					backgroundColor = backgroundColor.hsvChange(0, 30, 30)
				else:
					hey = 'B hsv(0, 30, 30)'
					backgroundColor = backgroundColor.hsvChange(0, 30, 20)
				if HOVER:
					hey += ' HOVER hsvChange(0, 20, 10)'
					backgroundColor = backgroundColor.hsvChange(0, 20, 10)
			else:
				if index.row() % 2==0:
					if HOVER:
						hey = 'A hsv(0, 10, -10) HOVER'
						backgroundColor = backgroundColor.hsvChange(0, 10, -10)
					else:
						hey = 'A hsv(0, 0, 10)'
						backgroundColor = backgroundColor.hsvChange(0, 0, 10)
				elif HOVER:
					hey = 'B hsv(0, 0, -15)'
					backgroundColor = backgroundColor.hsvChange(0, 0, -15)

			backgroundColor = backgroundColor.hsvChange(0, 50, 50)
			backgroundColor = backgroundColor.qcolor

		return fontColor, backgroundColor


class ColumnConfig(qgrid_columns.ColumnConfig2):
	def __init__(self, projectname=None, **swallow):
		SM = projectname in ('hakkebakke','solan3')
		self._icons = {
		    #'cache':   qicons.filetypes.abc.QPixmap,
		    'cache':   qicons.fileicons.maya_2018_ma.QPixmap,
		    'ass':     qicons.filetypes.document_12.QPixmap,
		    'command': qicons.filetypes.py.QPixmap,
		    'qshot':   qicons.film.clapper_blue.QPixmap,
		    'comp':    qicons.apps.nuke14.QPixmap,
		    'slap':    qicons.apps.nuke14.QPixmap,
		    'rvio':    qicons.fileicons.quicktime12.QPixmap,
		    #'arnold':  qicons.qshot.watermark.QPixmap,
		    'preview':  qicons.apps.arnold_brown.QPixmap,
		    'render':  qicons.apps.arnold_green.QPixmap,
		    'hair':    qicons.qshot.fur.QPixmap,
		    'houdini': qicons.apps.blender.QPixmap,
		    'still':   qicons.fileicons.image.QPixmap
		    }

		_columns_config = [
		    # code            name               datatype editable visible config
		    ('thumbnail',     '',            'filmstrip', False,  {'width':20}),
		    #('_thumbnail',       '',    'str', False,  {'hidden': True, 'width':20, 'columnGroup': 'Auditing'}),
		    ('status',        '\nStatus',        'str',   False,   True,   {'cellDelegateClass': QubeStatusDelegate,}),
		    ('status_orig',    'Status\nOrig',   'str',   False,   False,  {'columnGroup':'Auditing'}),
		    ('status_override',('Status\n'
		                        'Override'),     'str',   True,    False,  {'columnGroup':'Auditing'}),

		    ('id',            'Qube\nId',        'str',   False,   True,   {'align': 'left'}),
			('code',          'SORTCOLUMN',      'str',   False,   False,  {'private': True}),
			('name',          'Qube\nName',      'str',   False,   True,   {}),

		    ('rendertype',    ('RenderType\n'
		                       'Orig'),          'str',  True,   False,    {'columnGroup':'Auditing'}),
		    ('rendertype_override',('RenderType'), 'str',True,   True,     {'forceVisible': True,
		                                                                    'dataSetter': self._dataSetter_renderType,
		                                                                    'cellDelegateClass': icon_columns.IconTextDelegate}),

			('waiting',       'Work\nWait',      'int',   False,   True,   {}),
			('fucked',        'Work\nFail/Kill', 'int',   False,   True,   {}),
			('running',       'Work\nRun',       'int',   False,   True,   {}),
			('complete',      'Work\nDone',      'int',   False,   True,   {}),
			('chunks',        '\nTotal',         'int',   False,   True,   {}),
			('peak',          'Peak\nRAM',       'int',   False,   True,   {}),
			('cpu_use',       'Max\nCPU',        'int',   False,   True,   {}),
		    #('cpu_avg',       'Cpu\nAvg',       'int',   False,   True,   {}),
			('cpu_hours',     'Cpu\nhours',      'int',   True,    True,   {}),
			('work_avg',      'Work\nAvg',      'int',    False,   True,   {}),
		    ('week',          '\nWeek',          'int',   False,   True,   {'dataSetter': qgrid_formatters.week_dataSetter}),#{'cellClass': WeekCell, 'textAlign':'right'}),
			('timesubmit',    'Submitted',      'date',   True,    True,   {}),
			('timestart',     'Started',        'date',   True,    False,  {}),
			('timecomplete',  'Completed',      'date',   True,    True,   {}),
			('user',          '',                'str',   False,   True,   {}),
			('groups',        '',                'str',   False,   True,   {}),
			('api',           '',                'str',   False,   False,  {'columnGroup':'Auditing', 'private': not qshot.DEV}),
			#('arnold_log',    '',                'str',   False,   False,  {'columnGroup':'Auditing', 'private': not qshot.DEV}),
			#('dirty',         '',                'bool',  False,   False,  {'columnGroup':'Auditing', 'private': not qshot.DEV}),
			('project_id',    '',                'int',   True,    False,  {'columnGroup':'Auditing',}),
			('shot_id',       '',                'int',   True,    False,  {'columnGroup':'Auditing',}),
			('project_done',  '',                'bool',  False,   False,  {'columnGroup':'Auditing', 'private':  not qshot.DEV}),
		]

		columns_width = {' ': 30,
		                 'code': 0,
		                 'complete': 36,
		                 'cpu_hours': 46,
		                 'cpu_use': 33,
		                 'fucked': 46,
		                 'id': 44,
		                 'name': 313,
		                 'peak': 37,
		                 'running': 35,
		                 'status': 33,
		                 'timecomplete': 73,
		                 'timestart': 75,
		                 'timesubmit': 46,
		                 'type': 0,
		                 'waiting': 36,
		                 'week': 37,
		                 'work_avg': 38}

		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				if len(entry)==5:
					code, name, datatype, editable, config = entry
				else:
					code, name, datatype, editable, visible, config = entry
					config['hidden'] = not visible

				config = config or {}

				col = {
					'code':     code,
					'name':     code,
				    'tooltip': _help(code),
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
				}
				if not config.get('cellDelegateClass') and code!='thumbnail':
					col['cellDelegateClass'] = QubeTextDelegate

				#if code in ('id','pending','running','fucked','complete','peak','cpu_use','work_avg','cpu_hours'):
				#	col['cellClass'] = HideZeroCell
				if config:
					col.update(config)
				#col['headerName'] = code

				if code in columns_width:
					col['width'] = columns_width[code]

				self.columns.append(col)
			else:
				if not isinstance(entry, qgrid_columns.Column):
					raise TypeError(str(entry))
				if entry.code in columns_width:
					entry.width = columns_width[entry.code]
				self.columns.append(entry)

		self._add_auditing_columns()
		self.columns_by_name = dict([(c['name'], c) for c in self.columns])

	def _dataSetter_renderType(self, itemX, rowObjectX, colConfigX, rowDataX):
		value = rowDataX[colConfigX.code]
		result = {
			'value': value,
			'display': value,
			'pixmap': None,
			'sort': str(value).lower(),
			'hello': '2rfqedrq'
		}
		if 'preview' in value.lower() or 'preview' in rowDataX['rendertype'].lower():
			result['pixmap']= self._icons['preview']
		else:
			for prefix, icon in self._icons.items():
				if value.lower().startswith(prefix) or rowDataX['rendertype'].startswith(prefix) :
					result['pixmap']= icon
		return result


##		self.columns = []
##		columnconfig = []
##		#steps = config_tasks.get_steps('Shot', projectname)
##		i = [i for i,x in enumerate(_columns_config) \
##			 if isinstance(x, (list, tuple)) and x[0]=='scene'][0]
##		for y, step in enumerate(steps):
##			task_column = TaskSummaryColumn('task:'+step,
##			                         step.capitalize(),
##			                         editable = False,
##			                         width = 66,
##			                         step = step,
##			                         hidden = step in ('block','layout'),
##			                         headerIcon = config_tasks.get_step_icon(step).getQPixmap())
##			_columns_config.insert(i+y, task_column)
##
####		for code, name, datatype, editable, config in _columns_config:
####				col = {
####					'code':     code,
####					'name':     code,
####					'nicename': name or ' '.join([x.capitalize() for x in name.split('_')]),
####				    'width':    _columnWidths.get(code, 50),
####					'datatype': datatype,
####					'editable': editable
####				}
####				if config:
####					col.update(config)
####				self.columns.append(qgrid_columns.Column(**col))
##
##		self.columns_by_name = dict([(c['name'], c) for c in self.columns])

def _help(column):
	DOC = {
		('status',    "The job's Qube status"),
		('id',        "Qube id"),
		('name',      "Qube job name"),
		('waiting',   'Number of job chunks pending in Qube'),
		('fucked',    'Number of job chunks killed or failed in Qube'),
		('running',   'Number of job chunks running in Qube'),
		('complete',  'Number of job chunks completed in Qube'),
		('peak',      'Maximum amount of memory used rendering the job (Arnold only)'),
		('cpu_use',   'Maximum CPU use while rendering the job (Arnold only)'),
		('cpu_avg',   'Average amount of CPU use while rendering the job (Arnold only)'),
		('cpu_hours', ('Total amount of time spent rendering the job, including retries.'
		              '\n\nNote that because of a bug in Qube, this number isn\'t always'
		              ' accurate. If, for example you kill a job and then retry it a'
		              ' week later, Qube may claim that the job took a week to render.')),
		('work_avg',  'Average render time per chunk'),
		('week',      ("The week the job was completed. If it still isn't done, the"
		              " week number indicates the week that the job was submitted"))
	}
	TOOLTIPS = dict((k,v) for k,v in DOC)
	return TOOLTIPS.get(column,'') if column else DOC





class RenderTypeDelegate(icon_columns.IconTextDelegate):
	# FixMe: IconTextDelegate and ImageDelegate kind'a overlap
	narrowColumn_iconOnly = 35
	narrowColumn_textBelow = False
	def getCellDataX(self, index):
		itemX, colConfigX, rowDataX, cellDataX = super(RenderTypeDelegate, self).getCellDataX(index)

		ICONS = {}

	def paint(self, painter, option, index):
		'''Paints an icon on the left of the text'''
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		painter.save()
		self.paintBackground(painter, option, index, colConfigX)

		icon = cellDataX.get('icon', cellDataX.get('pixmap'))

		if rowDataX.get('entity_type')=='Note'\
		   and rowDataX.get('closed'):
			# closed notes textColor hack
			fontColor = QtGui.QColor(188,188,188)
		else:
			fontColor, x = self.getColors2019(painter, option, index, colConfigX)
		painter.setPen(fontColor.toRgb())

		value = cellDataX['display']
		r = option.rect
		x, y, width, height = (option.rect.x(), option.rect.y(),
		                       option.rect.width(), option.rect.height())
		iconPos = [x + 2, y+2]
		textPos = [x + 22, y+2]

		self._doPaint(painter, icon, value, x, y, width, height, iconPos, textPos,
		              itemX, colConfigX, rowDataX, cellDataX, rect=option.rect)

	def _doPaint(self, painter, icon, value, x, y, width, height, iconPos, textPos,
	             itemX, colConfigX, rowDataX, cellDataX, drawText=True, rect=None):
		if width <= self.narrowColumn_iconOnly:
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
		elif cellDataX.get('offsetText') in (0, False):
			textPos = [rect.x()+2, rect.y()+2]
		if drawText:
			painter.drawText(textPos[0], textPos[1], width-2, height-2,
		                     Qt.AlignLeft | Qt.AlignTop, value)
		painter.restore()

##		if colConfigX.code=='project_entity': # Note page hack - perhaps actual painting should be separate method
##			d = rowDataX
##			painter.drawText(r.x() + 22,
##						     r.y() + 2,
##						     r.width() - 6,
##						     r.height() - 2,
##						     Qt.AlignLeft | Qt.AlignTop,
##						     d['link_code'] or '')
##			fontColor = QtGui.QColor(155,155,155)
##			painter.setPen(fontColor.toRgb())
##			painter.drawText(r.x() + 2,
##						     r.y() + 22,
##						     r.width() - 6,
##						     r.height() - 2,
##						     Qt.AlignLeft | Qt.AlignTop,
##						     '(%s)' % d['projectname'])
##		else:
##			if r.height()<30 and colConfigX.code in ('start_date','due_date'):
##				# cheap hack - dont draw both lines of text when row height is < 30
##				value = value.split('\n')[0]


if __name__=='__main__':
	colConfig = ColumnConfig()
	for code, text in _help(None):
		print colConfig.columns_by_name[code]['nicename'].replace('\n', ' ').strip()
		print text
		print '-'*100