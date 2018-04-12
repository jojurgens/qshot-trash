import time
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qgrid2.columns as qgrid_columns
from qshot.loggers import register_logger
import qshot.qgrid2.data
import qshot.qgrid2.delegates
import qshot.programs.dragon.cuts as cuts
import qshot.entities.prettydate as prdate
import qshot.qgrid2.delegates as qgrid_delegates
import qshot.config2.color as colorconf
from qshot.qt.color import Color2

_LOGNAME = 'qshot.entities.user.page.user_columns'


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

IS_DEV = False
class ColumnConfig(qgrid_columns.ColumnConfig2):#import qshot.qgrid2.grid_delegate as delegate
	__debug = register_logger(_LOGNAME + '.ColumnConfig').debug

	def __init__(self, projectname=None, **swallow):
		self.__debug('')
		SM = projectname in ('hakkebakke','solan3')

		_columns_config = [
		    ('id'                 ,   'kuk'                 , 'str', False, False, {}),
		    ('host'               ,   'Host'                , 'str', False, True, {}),
		    ('state'              ,   'Qube\nState'         , 'str', False, True, {}),
		    #('comprank_group'    ,   'Rank\nGroup'         , 'str', False, True, {}),
		    ('host_comprank'      ,   'Comp\nRank'          , 'str', False, True, {}),
		    ('host_owner'         ,   'Host\nOwner'         , 'str', False, True, {}),
		    ('host_ram'           ,   'Host\nRAM'           , 'str', False, True, {}),
		    ('host_description'   ,   'Host\nDescription'   , 'str', False, True, {}),
		    ('entity/type'        ,   'Entity/\nRender Type', 'str', False, True, {}),
		    ('job_name'           ,   'Job\nName'           , 'str', False, True, {}),
		    ('job_id'             ,   'Job\nId'             , 'int', False, True, {}),
		    ('job_user'           ,   'Job\nUser'           , 'str', False, True, {}),
		    ('job_priority'       ,   'Job\nPriority'       , 'int', False, True, {}),
		    ('project'            ,   '\nProject'           , 'str', False, True, {}),
		    ('seq'                ,   '\nSeq'               , 'str', False, True, {}),
		    ('shot'               ,   '\nShot'              , 'str', False, True, {}),
		    ('step'               ,   '\nStep'              , 'str', False, True, {}),
		    ('type'               ,   '\nType'              , 'str', False, True, {}),
		    ('work_name'          ,   'Work\nName'          , 'str', False, True, {}),
		    ('work_id'            ,   'Work\nId'            , 'int', False, True, {}),
		    ('work_timestart'     ,   'Work\nTimestart'     , 'str', False, True, {}),
		    ('work_timetotal'     ,   'Work\nTimetotal'     , 'str', False, True, {}),
		    ('job_timesubmit'     ,   'Job\nSubmit'         , 'str', False, True, {}),
		    ('job_timestart'      ,   'Job\nStart'          , 'str', False, True, {}),
		    ('job_timetotal'      ,   'Job\nTotal'          , 'str', False, True, {}),
		    ('job_tally_running'  ,   'Job\nRunning'        , 'int', False, True, {}),
		    ('job_tally_completed',   'Job\nCmpl'           , 'int', False, True, {}),
		    ('job_tally_pending'  ,   'Job\nPnd'            , 'int', False, True, {}),
		    ('job_tally_failed'   ,   'Job\nFail'           , 'int', False, True, {}),
		]
		columns_width = {'shot': 100, 'seq': 55, 'work_timestart': 117, 'host_ram': 56, 'job_timetotal': 54, 'work_timetotal': 100, 'job_id': 50, 'job_tally_completed': 54,
		                 'job_tally_failed': 94, 'job_user': 101, 'job_tally_pending': 41, 'job_priority': 37, 'type': 100, 'job_name': 402, 'job_tally_running': 56,
		                 'job_timestart': 114, 'entity/type': 174, 'host_owner': 134, 'host': 100, 'host_comprank': 64, 'host_description': 89, 'step': 60, 'work_name': 63, 'project': 63, 'job_timesubmit': 119, 'work_id': 39}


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
				    'cellDelegateClass': QubeDelegate,
				    #'cellClass': CutTextCell,
				    #'tooltip': cuts.HELP.get(code,''),
				    #'toolTip': cuts.HELP.get('code',''),
					#'grouping': code not in  no_grouping,
					'nicename': name,
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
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

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		self._add_auditing_columns(private=True)



class QubeDelegate(qgrid_delegates.BaseDelegate):

	def __init__(self, *args, **kwargs):
		self._colors = colorconf.ColorConfig2
		self._colors.qubeHostColors()
		super(QubeDelegate, self).__init__(*args, **kwargs)

	def paint2(self, painter, option, index):
		r = option.rect
		item, colConfig, rowSourceData, cellDataX = self.getCellDataX(index)

	def getColors2019(self, painter, option, index, columnConfig,
	                  itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		supah = qgrid_delegates.BaseDelegate.getColors2019
		fontColor, backgroundColor = supah(self, painter, option, index, columnConfig,
		                                   itemX, colConfigX, rowDataX, cellDataX)
		if not self._cachedColors:
			# the contents of this is lost when running qshot.lib.refresh
			self.cachedColors()

		colorConfig = self._colors.qubeHostColors()

		if not colorConfig:
			# The _stepColors dict on the Colors class may have been emptied,
			# for example by code reload
			colorConfig = self._colors.qubeHostColors(refresh=True)
##		fontColor = self._cachedColors['text'].qcolor
##		fontColorSelected = colorConfig['textSelectedRow']['qcolor']

		if (rowDataX['entity_type'] == 'Job' \
		    and rowDataX['job_name'])\
		   or (rowDataX['entity_type'] == 'Agenda' \
		       and rowDataX['state']=='running'):
			COLORS = colorConfig['running']

		elif rowDataX['state'] in ('idle','pending'):
			COLORS = colorConfig['idle']
			#if rowDataX['hostinfo']['total_cpus'] == 0:
			#	COLORS = COLORS['locked']
			#else:
			#	COLORS = COLORS['idle']
		elif rowDataX['state']=='locked':
			COLORS = colorConfig['locked']
		elif rowDataX['state']=='down':
			COLORS = colorConfig['down']
		elif rowDataX['state']=='complete':
			COLORS = colorConfig['complete']
		elif rowDataX['state']=='running':
			COLORS = colorConfig['running']
		else:
			COLORS = colorConfig['none']
		fontColor = COLORS['qcolor']
		return fontColor, backgroundColor

	###def cachedColors(self, color=''):
	##	super(QubeDelegate, self).cachedColors(color)

	def getColors2019_backgroundColor(self, painter, option, index, columnConfig,
	                  itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		if not self._cachedColors:
			# the contents of this is lost when running qshot.lib.refresh
			self.cachedColors()

		colorConfig = self._colors.qubeHostColors()

		if not colorConfig:
			# The _stepColors dict on the Colors class may have been emptied,
			# for example by code reload
			colorConfig = self._colors.qubeHostColors(refresh=True)
		fontColor = self._cachedColors['text'].qcolor
		fontColorSelected = colorConfig['textSelectedRow']['qcolor']

		if (rowDataX['entity_type'] == 'Job' \
		    and rowDataX['job_name'])\
		   or (rowDataX['entity_type'] == 'Agenda' \
		       and rowDataX['state']=='running'):
			COLORS = colorConfig['running']

		elif rowDataX['state'] in ('idle','pending'):
			COLORS = colorConfig['idle']
			#if rowDataX['hostinfo']['total_cpus'] == 0:
			#	COLORS = COLORS['locked']
			#else:
			#	COLORS = COLORS['idle']
		elif rowDataX['state']=='locked':
			COLORS = colorConfig['locked']
		elif rowDataX['state']=='down':
			COLORS = colorConfig['down']
		elif rowDataX['state']=='complete':
			COLORS = colorConfig['complete']

		HOVER = self.delegateConfig['hoverRows']\
	        and (option.state & QtGui.QStyle.State_MouseOver)
		SELECTED = option.state & QtGui.QStyle.State_Selected

		if SELECTED:
			fontColor = fontColorSelected

			if index.row() % 2==0:
				backgroundColor = COLORS['qbrushSelectedDark']
				if HOVER:
					backgroundColor = COLORS['qbrushSelectedHoverDark']
			else:
				backgroundColor = COLORS['qbrushSelected']
				if HOVER:
					backgroundColor = COLORS['qbrushSelectedHover']

		elif HOVER:
			backgroundColor = COLORS['qbrushHover']
		else:
			# default colors
			if self.delegateConfig['alternatingRowColors']\
		       and self.__class__.__name__ != 'HtmlBoxDelegate':
				# alternating light/self.dark rows
				if index.row()%2==0:
					# dark/light are wrong!
					backgroundColor = COLORS['qbrushDarker']
				else:
					# no alternating colors in boxView
					backgroundColor = COLORS['qbrush']
			else:
				backgroundColor = COLORS['qbrush']

		return fontColor, backgroundColor

	###def cachedColors(self, color=''):
	##	super(QubeDelegate, self).cachedColors(color)

	def cachedColors(self, color=''):
		gridColors = colorconf._colorconfig.grid
		if self.columnSingle and 'colorOverrides2019' in self.columnSingle.__dict__.keys():
			gridColors = gridColors.copy()
			gridColors.update(self.columnSingle.colorOverrides2019)

		if not self._cachedColors \
		   or gridColors['colors_updated_by_gui'] not in (False, (False, False, False)):
			self._cachedColors.update({
				'rowSelected':        Color2(gridColors['rowSelected']),
				#'rowHover':          Color2(gridColors['rowHover']),
			    'rowHover':           Color2(gridColors['rowDark']).hsvChange(200, 0, 10),
				'fontColor':          Color2(gridColors['text']).qcolor.toRgb(),
				#'font_QColor':       QtGui.QColor(255,0,255),
				#'textDimmed':        QtGui.QColor(175,175,175),

			    # stupid old shit - refactor that was never completed
				##'row Light':   Color2(gridColors['rowLight']),
				##'row Dark':    Color2(gridColors['rowDark']),

				'rowLightRefactor':   Color2(gridColors['rowLight']),
				'rowDarkRefactor':    Color2(gridColors['rowDark']),

				'groupRowBackground': Color2(gridColors['groupRowBackground']).qcolor,
				'groupRowBorder':     Color2(gridColors['groupRowBorder']).qcolor,
				'groupRowLine':       Color2(gridColors['groupRowLine']).qcolor,


				'note:rowLight':      Color2(gridColors['rowLight']),
				'note:rowDark':       Color2(gridColors['rowDark']),

				'gridLines':        Color2(gridColors['gridLines']),
				'text':             Color2((40,40,40)),
				#'textDimmed':       QtGui.QColor(175,175,175),
				'veryDimmed':       QtGui.QColor(140,140,140)

			})
			self._cachedColors.pop('rowLight',None)
			self._cachedColors.pop('rowDark',None)

			# hard coded hack to use lighter hover and selection colors if light gui
			if gridColors['rowDark'][0] > 150 or gridColors['rowDark'][0] > 150:
				self._cachedColors['rowHover'] = Color2(gridColors['light:rowHover'])
				self._cachedColors['rowSelected'] = Color2(gridColors['light:rowSelected'])

			self._cachedColors['rowSelectedDark']       = self._cachedColors['rowSelected'].hsvChange(200, 0, 10)
			self._cachedColors['rowSelected_hover']     = self._cachedColors['rowSelected'].hsvChange(0, 10, 23)
			self._cachedColors['rowSelectedDark_hover'] = self._cachedColors['rowSelectedDark'].hsvChange(0, 10, 23)
			self._cachedColors['rowVerticalSelect']     = self._cachedColors['rowSelected'].hsvChange(0, 20, 0)
			self._cachedColors['rowVerticalSelectDark'] = self._cachedColors['rowSelected'].hsvChange(0, 20, 10)

			cached2 = {}
			for k, v in self._cachedColors.items():
				if isinstance(v, Color2):
					cached2[k] = {
						'color': v,
						'rgb': v.rgb,
						'qbrush': v.qbrush,
						'qcolor': v.qcolor}
				elif isinstance(v, QtGui.QColor):
					rgb = v.red(), v.green(), v.blue()
					cached2[k] = {
						'color':  Color2(rgb),
						'rgb':    rgb,
						'qbrush': QtGui.QBrush(v),
						'qcolor': v}

			self._cachedColors2 = cached2

		if color:
			return self._cachedColors[color]
		else:
			return self._cachedColors
