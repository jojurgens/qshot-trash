from __future__ import division
import os, sys
import datetime as dt
import qshot
from qshot import constants as c
import qshot.lib.helpers as h
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as CONFIG
import qshot.gui.pages.tabs as tabs
import qshot.gui.pages.entity_page as entity_page
import qshot.qgrid.delegates as qgrid_delegates
import qshot.qgrid.data as qgrid_data
import qshot.qgrid.columns as qgrid_columns
import qshot.qt.style.config.color as colorconf
from qshot.qt.color import Color2
from qshot.qsix import long

class ColumnConfig(qgrid_columns.ColumnConfig2):#import qshot.qgrid.grid_delegate as delegate
	def __init__(self, project, gridConfig):
		self.project, self.gridConfig = project, gridConfig
		_columns_config = [
		    ('id'                  , '\nOrder',          'int', False, True,  {}),
		    ('name'                , '',                 'str', False, True,  {}),
		    ('state'               , '',                 'str', False, True,  {}),
		    ('count'               , '\nImages',         'str', False, False, {}),
		    ('host'                , '',                 'str', False, False, {}),
		    ('host_category'       , 'Host\nCategory',   'str', False, True,  {}),
		    ('host_rank'           , 'Host\nRank',       'str', False, True,  {}),
		    #('timecumulative_min' , 'Elapsed',          'int', False, True,  {}),
		    ('timetotal_min'       , 'RunTime\nMinutes', 'int', False, True,  {}),
		    ('timetotal'           , '\nTimetotal',      'int', False, True,  {}),
		    #('cpu_minutes'        , '',                 'str', False, True,  {}),
		    ('timestart'           , '\nStarted',        'str', False, True,  {}),
		    ('timecomplete'        , '\nCompleted',      'str', False, True,  {}),
		    ('time_ago'            , 'Completed\nWhen',  'str', False, True,  {}),
		    #('type'               , '', 'str', False, True,  {}),
		    #('instance_id'        , '', 'int', False, False, {}),
		    #('output'             , '', 'str', False, True,  {}),
		    #('eta_remaining'      , '', 'str', False, False, {}),
		    ('last_update'         , '', 'str', False, False, {})
		]
		columns_width = {}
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

		self.columns_by_name = dict([(col['name'], col) for col in self.columns])
		self._add_auditing_columns(private=True)


class Page(entity_page.EntityPage):
	page_type = 'QubeFrames'

	_config_overrides = {
	    c.PAGE_CLASSES_WITH_OVERRIDES: {
	        c.QGRID_MENU: None,
	        c.QGRID_COLUMNS: ColumnConfig
	        },
	    'config': {
	        'auto_load': True,
	        'gridViews-2017': ['grid'],
	        'has_sidebar': False,
	        'has_subtabs': False,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}
	def __init__(self, parent, **kwargs):
		super(Page, self).__init__(parent, **kwargs)

	def load(self, projectfile):
		raise Exception('sljksdksldlskldksldlk')


class QubeFramesTab(tabs.PagePanel):
	"""This is some crazy ugly code that is only for demo purposes"""
	def __init__(self, parent, **kwargs):
		super(QubeFramesTab, self).__init__(parent, **kwargs)

	def build(self):
		self.content = Page(self,
		                    project = self.parent_page_config['project'],
		                    objectName2018='QubeFrames',
		                    APPX = self.appx)
		self.content.build()

		import qshot.entities.computer.page.computer_load as computer_load
		self.hosts = computer_load.load(qube_only=True)
		self.hosts = dict((x['code'].lower(),x) for x in self.hosts)

	def loadPanel(self, parentPageData, secretArg=''):
		if secretArg!='strutsetryne':qshot.RAISE_HELL('strutsetryne')
		import qb
		from . import render_page.qube.qube_db as qdb
		from . import render_page.qube.qube_jobinfo3 as qube_jobinfo3

		job_id = parentPageData[0].get('job_id', parentPageData[0].get('id'))
		if not job_id:
			self.clear()
			return
		jobs = qb.jobinfo(['agenda', 'subjobs'], {'id': job_id})
		#qube_jobinfo3.
		jobdata = qube_jobinfo3.get_jobs(jobs)
		if not jobdata:
			return
		#agendas = [x['agenda'] for x ]
		for ag in jobdata[0]['agenda']:
			ag['entity_type'] = 'agenda'
			ag['id'] = '%04d' % ag['id']
			ag['state'] = ag['status']
			if ag['hostinfo']:
				ag['host_category'] = ag['hostinfo']['category']
				ag['host_rank'] = ag['hostinfo']['comprank']
			else:
				ag['host_category'] = ag['host_rank'] = ''

			if ag['timestart']:
				ag['timestart'] = ag['timestart'].strftime('%Y-%m-%d %H.%M')
			else:
				ag['timestart'] = ''

			if ag['timecomplete']:
				ag['time_ago']     = h.time_ago(ag['timecomplete'], show_hours_today=True)
				ag['timecomplete'] = ag['timecomplete'].strftime('%Y-%m-%d %H.%M')
			else:
				ag['timecomplete'], ag['time_ago'] = '', ''

			if ag['timetotal']:
				ag['timetotal_min'] = str(int(ag['timetotal'].seconds//60))+' '
				hours, remainder = divmod(ag['timetotal'].seconds, 3600)
				minutes, seconds = divmod(remainder, 60)
				if hours:
					ag['timetotal'] = '%s h, %s min ' % (hours, minutes)
				elif minutes:
					ag['timetotal'] = '%s min ' % minutes
				else:
					ag['timetotal'] = '%s sec ' % seconds
			else:
				ag['timetotal_min'] = ''

			for k, v in ag.items():
				if isinstance(v, (long,int, dt.datetime)):
					ag[k] = str(v)
				elif isinstance(v, float):
					ag[k] = str(round(v, 1))
				elif isinstance(v, (long,int)):
					ag[k] = str(v)

				if ag[k] == '0':
					ag[k] = ''

		self.content.pageGrid.LOADER.fillGrid(jobdata[0]['agenda'])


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
				'rowSelected':        Color2(gridColors['gridColors_rowSelected']),
				#'rowHover':          Color2(gridColors['rowHover']),
			    'rowHover':           Color2(gridColors['gridColors_rowDark']).hsvChange(200, 0, 10),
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
