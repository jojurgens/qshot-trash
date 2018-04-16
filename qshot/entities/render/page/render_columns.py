import time
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
from qshot.qgrid.columns import Column
from qshot.loggers import register_logger
import qshot.qgrid.data
import qshot.qgrid.delegates
import qshot.programs.dragon.cuts as cuts
import qshot.entities.prettydate as prdate
import qshot.entities.render.page.scratch as scratch

_LOGNAME = 'qshot.entities.user.page.user_columns'

class CutTextCell(qshot.qgrid.data.Cell):
	def set_data(self):
		tm = time.time()
		super(CutTextCell, self).set_data()

##		tooltip = self._columnConfig.tooltip
##		colname = self._columnConfig.code
##		if colname in self._rowSourceData['calculations']:
##			tooltip += '<br><b>%s</b>' % self._rowSourceData['calculations'][colname]
##		self.tooltip = tooltip

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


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

class QubeStatusDelegate(qshot.qgrid.delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		super(QubeStatusDelegate, self).__init__(*args, **kwargs)
		self._icons = {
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
		    'deleted':   qicons.balls.greyDark.QPixmap}

	def paint(self, painter, option, index):
		painter.save()
		cell = index.internalPointer().itemData[index.column()]
		fontColor, backgroundColor = super(QubeStatusDelegate, self)\
		    .getColors(painter, option, index, cell)

		if cell['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, cell)

		self.paintBackground(painter, option, index)
		r = option.rect

		if cell._rowSourceData['status']:
			pixmap = self._icons.get(cell._rowSourceData['status'],None)
			if pixmap:
				if r.width() > 49:
					painter.drawPixmap((option.rect.left() + 2),
					                   option.rect.y()+2, pixmap)
				else:
					painter.drawPixmap((option.rect.left() + 10),
					                   option.rect.y()+2, pixmap)

		painter.setPen(fontColor.toRgb())

		value = cell['value_display']

		if r.width() > 49:#hack
			painter.drawText(r.x() + 22,
		                     r.y() + 2,
		                     r.width() - 6,
		                     r.height() - 2,
		                     Qt.AlignLeft | Qt.AlignTop,
		                     cell['value_display'])
		elif r.height() > 30 and r.width() > 30:
			painter.drawText(r.x() + 2,
		                     r.y() + 20,
		                     r.width() - 6,
		                     r.height() - 2,
		                     Qt.AlignLeft | Qt.AlignTop,
		                     cell['value_display'])
		painter.restore()
		self.drawGrid(painter, option, index)



class QubeTextDelegate(qshot.qgrid.delegates.BaseDelegate):

	def getColors(self, painter, option, index, data, **kwargs):
		fontColor, backgroundColor = qshot.qgrid.delegates.BaseDelegate.getColors(self, painter, option, index, data, **kwargs)

		return scratch.QubeTextDelegate_getColors(self, painter, option, index,
		                                          data, fontColor, backgroundColor, **kwargs)


##import qshot.entities.render.page.scratch as scratch
##class ColorDebugDelegate(QubeTextDelegate):
##
##	def paint(self, *args, **kwargs):
##		fontColor, backgroundColor = super(ColorDebugDelegate, self).getColors(*args, **kwargs)
##
##		rect = args[1].rect
##		height = rect.height()
##		painter = QtGui.QPainter()
##		painter.save()
##		#try:
##		#	painter.setPen(fontColor.toRgb()) # cache this! # fontColor.toRgb().red(),fontColor.toRgb().green(),fontColor.toRgb().blue()
##		#except:
##		#	painter.setPen(fontColor)
##
##		painter.drawText(rect.x() + 2, rect.y() + 2,
##	                     rect.width() - 4, rect.height() - 4,
##	                     Qt.AlignTop | Qt.AlignLeft,
##	                     "ANAL")
##		painter.restore()
##		return fontColor, backgroundColor
##
##	def paintText(self, *args, **kwargs):
##		pass

import qshot.entities.prettydate as prdate
class DateCell(qshot.qgrid.data.Cell):
	_lazy = True

	def set_data(self):
		tm = time.time()

		self.value = self._rowSourceData.get(self._columnConfig.code)
		self.value_sort = str(self.value)
		datestr = prdate.THE_FINAL_DATEFORMATTER_EVER_2017(
		    self._columnConfig.code, self.value, RENDERPAGE_REFACTOR=True)
		self.value_display = datestr

		# Task cells should have arrow or calendar icon.
		# Deprecated for now since we use nicestDateSetterEver, not task_summary_pretty_date
		icon = None

		self.value_grouping = self.value_display.split('\n')[0]
		if icon:
			self.pixmap = icon.getQPixmap()

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


class HideZeroCell(qshot.qgrid.data.Cell):
	"""Dont't display anything if value is zero or less"""
	_lazy = True
	def set_data(self):
		tm = time.time()
		self.value = self._rowSourceData.get(self._columnConfig.code)
		self.value_sort = str(self.value)
		if self.value in (666, -1, -1, -3, 0, '', None):
			self.value_display = ''
			self.value_grouping = 'None'
		else:
			self.value_display = self.value_grouping = str(self.value)
		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


class WeekCell(qshot.qgrid.data.Cell):
	"""Dont't display anything if value is zero or less"""
	_lazy = True
	def set_data(self):
		tm = time.time()
		v = self.value = self._rowSourceData.get(self._columnConfig.code)
		if v[0] and v[1]:
			self.value_display = '%02d' % v[1]
			self.value_sort = self.value_grouping = '%s / %02d' % (v[0], v[1])
		else:
			self.value_display = ''
			self.value_sort = self.value_grouping = '? / ?'

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


IS_DEV = False
class ColumnConfig(object):#import qshot.qgrid.grid_delegate as delegate
	__debug = register_logger(_LOGNAME + '.ColumnConfig').debug
	def __init__(self, projectname=None, **swallow):
		self.__debug('')
		SM = projectname in ('hakkebakke','solan3')

		_columns_config = [
		    # code            name               datatype editable visible config
		    ('status',        '\nStatus',        'str',   False,   True,   {'cellDelegateClass': QubeStatusDelegate,}),
		    ('status_orig',    'Status\nOrig',   'str',   False,   False,  {'columnGroup':'Auditing'}),
		    ('status_override',('Status\n'
		                        'Override'),     'str',   True,    False,  {'columnGroup':'Auditing'}),
		    ('id',            'Qube\nId',        'int',   False,   True,   {}),
			('code',          'SORTCOLUMN',      'str',   False,   False,  {'private':True}),
			('name',          'Qube\nName',      'str',   False,   True,   {}),
			('rendertype',    'Render\nType',    'str',   True,    False,   {'forceVisible': True}),
			#('type',          '\nSoftware',     'str',   False,   False,  {}),
			#('colorDebug',    'Color\nDebug',   'str',   False,   False,  {'hidden':True, 'private':True}),
			('waiting',       'Work\nWait',      'int',   False,   True,   {}),
			('fucked',        'Work\nFail/Kill', 'int',   False,   True,   {}),
			('running',       'Work\nRun',       'int',   False,   True,   {}),
			('complete',      'Work\nDone',      'int',   False,   True,   {}),
			('chunks',        '\nTotal',         'int',   False,   True,   {}),
			('peak',          'Peak\nRAM',       'int',   False,   True,   {}),
			#('cpu_use',       'Max\nCPU',       'int',   False,   True,   {}),
		    #('cpu_avg',       'Cpu\nAvg',       'int',   False,   True,   {}),
			('cpu_hours',     'Cpu\nhours',      'int',   True,    True,   {}),
			('work_avg',      'Work\nAvg',       'int',   True,    True,   {}),
		    ('week',          '\nWeek',          'int',   False,   True,   {'cellClass': WeekCell, 'textAlign':'right'}),
			('timesubmit',    'Submitted',       'str',   True,    True,   {'cellClass': DateCell,}),
			('timestart',     'Started',         'str',   True,    False,  {'cellClass': DateCell,}),
			('timecomplete',  'Completed',       'str',   True,    True,   {'cellClass': DateCell,}),
			('user',          '',                'str',   False,   True,   {}),
			('groups',        '',                'str',   False,   True,   {}),
			('api',           '',                'str',   False,   False,  {'columnGroup':'Auditing', 'private': True}),
			('arnold_log',    '',                'str',   False,   False,  {'columnGroup':'Auditing', 'private': True}),
			('dirty',         '',                'str',   False,   False,  {'columnGroup':'Auditing', 'private': True}),
			('project_id',    '',                'str',   True,    False,  {'columnGroup':'Auditing'}),
			('shot_id',       '',                'str',   True,    False,  {'columnGroup':'Auditing'}),
			('project_done',  '',                'str',   False,   False,  {'columnGroup':'Auditing', 'private': True}),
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
				    #'cellDelegateClass': QubeTextDelegate if not config.get('cellDelegateClass'),
				    'cellClass': CutTextCell,
				    'tooltip': _help(code),
				    #'toolTip': cuts.HELP.get('code',''),
					#'grouping': code not in  no_grouping,

					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if not config.get('cellDelegateClass'):
					col['cellDelegateClass'] = QubeTextDelegate

				if code in ('id','pending','running','fucked','complete','peak','cpu_use','work_avg','cpu_hours'):
					col['cellClass'] = HideZeroCell
				if config:
					col.update(config)
				#col['headerName'] = code

				if code in columns_width:
					col['width'] = columns_width[code]

				self.columns.append(col)
			else:
				if not isinstance(entry, Column):
					raise TypeError(str(entry))
				if entry.code in columns_width:
					entry.width = columns_width[entry.code]
				self.columns.append(entry)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])


	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])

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
####				self.columns.append(Column(**col))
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


if __name__=='__main__':
	colConfig = ColumnConfig()
	for code, text in _help(None):
		print colConfig.columns_by_name[code]['nicename'].replace('\n', ' ').strip()
		print text
		print '-'*100