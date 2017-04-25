import time
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qgrid2.columns as qgrid_columns
from qshot.loggers import register_logger
import qshot.qgrid.data
import qshot.qgrid.delegates
import qshot.programs.dragon.cuts as cuts
import qshot.entities.prettydate as prdate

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
class ColumnConfig(qgrid_columns.ColumnConfig2):#import qshot.qgrid.grid_delegate as delegate
	__debug = register_logger(_LOGNAME + '.ColumnConfig').debug

	def __init__(self, projectname=None, **swallow):
		self.__debug('')
		SM = projectname in ('hakkebakke','solan3')

		_columns_config = [
		    ('id'                 ,   'kuk'                 , 'str', False, False, {}),
		    ('host'               ,   'Host'                , 'str', False, True, {}),
		    ('comprank_group'               ,   'Rank\nGroup'      , 'str', False, True, {}),
		    ('host_comprank'               ,   'Comp\nRank'      , 'str', False, True, {}),
		    ('host_owner'               ,   'Host\nOwner'      , 'str', False, True, {}),
		    ('host_ram'               ,   'Host\nRAM'      , 'str', False, True, {}),
		    ('host_description'               ,   'Host\nDescription'      , 'str', False, True, {}),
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
				    #'cellDelegateClass': CutTextDelegate,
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