from __future__ import division

"""
Fairly dentical, merge:
qshot.entities.taskworkpivot.page.taskworkpivot_columns_scratch
qshot.entities.qclock.page.qclock_columns_scratch
"""

import datetime as dt
import pprint

import qshot
from qshot import TYPE_CHECKING
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.widgets.lineEdit2 import FunkyFloatEdit
import qshot.gui.columns.icon_columns as icon_columns
from qshot.apps.qclock.config import columnkeys as ck

from qshot.apps.qclock.config import SHOW_COMMENT_POPUP
import datetime as dt

import qshot
from qshot.entities.task.page.task_columns import TaskStepColumn
import qshot.config.tasks as config_tasks
import qshot.apps.qclock.config as clockconfig
import qshot.gui.columns.status


from qshot import loggers
LOG = loggers.getLogger(__name__)

if TYPE_CHECKING:
	from qshot.apps.qclock.api.mega_shitball_query import TaskWorkEntry, DayPlaceHolder

if 1:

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

	from qshot.qt.color import Color2

	def dayColumn_dataSetter(self, x, xx, columnConfig, rowDataX):
		"""
		rowDataX looks like this: {'taskgroup.category': 'Etterarbeid', 'taskgroup.label': 'Etterarbeidskoordinator', '1': 3.0, '2': 2.0, '3': 0, '4': 2.0, '5': 0, '6': 0, '7': 0, '8': 0, '9': 0, '10': 0, '11': 0, '12': 0, '13': 0, '14': 0, '15': 1.0, '16': 22.0, '17': 0, '18': 0, '19': 0, '20': 0, '21': 0, '22': 0, '23': 0, '24': 0, '25': 0, '26': 0, '27': 0, '28': 0, '29': 0, '30': 0, '31': 0, 'total': '30 h', 'total_days': '4 d', 'taskgroup.number': 511160, 'taskgroup.category_number': '51', 'id': 2308, 'taskgroup.ended': 0, 'taskgroup.projectname': 'pca_tv_270', 'taskgroup_name': 'Etterarbeid - Etterarbeidskoordinator', 'code': 'Etterarbeid - Etterarbeidskoordinator', 'username': 'Jo', 'step': None, 'project.id': 1775, 'project.code': 'pca_tv_270', 'project.name': 'PCA TV 270', 'project.type': 'Commercial', 'project.brand': 'rein film', 'project.department': 3, 'project.status': 'Active', 'user.id': 15, 'user.tb': 53, 'user.shortname': 'Jo', 'task.id': 347807, 'task.code': 'Etterarbeid - Etterarbeidskoordinator', 'task.status': 'wtg', '_thumbnail': None, 'entity_type': 'TaskWork', ck.tpiv_month: 1, 'year': 2024, 'taskgroup_id': 2308, '_hello': 'we323hd', 'project': {'id': 1775, 'code': 'pca_tv_270', 'name': 'PCA TV 270', 'type': 'Commercial', 'brand': 'rein film', 'department': 3, 'status': 'Active', 'entity_type': 'Project'}, 'user': {'id': 15, 'tb': 53, 'shortname': 'Jo', 'entity_type': 'User', 'code': 'Jo'}, 'taskgroup': {'category': 'Etterarbeid', 'label': 'Etterarbeidskoordinator', 'number': 511160, 'category_number': '51', 'ended': 0, 'projectname': 'pca_tv_270', 'entity_type': 'TaskGroup'}, 'projectname': 'pca_tv_270', 'thumbnail': 'not_extracted'}

		"""
		today = dt.date.today()

		hours = rowDataX.get(columnConfig.code) # type: TaskWorkEntry
		foregroundColor = None

		if 1:
			try:
				date = dt.date(rowDataX[ck.tpiv_year], rowDataX[ck.tpiv_month], int(columnConfig.code))
			except ValueError:
				# February 31 etc
				return {
					'value': 0,
					'display': '-',
					'backgroundColor':  Color2('#383f45'),
					'foregroundColor':  Color2((127, 127, 127))
				}
			"""values = {
				'ended': rowDataX['taskgroup.ended'],
				#'days': rowDataX['qr_days'],
				#'day': rowDataX['qr_days'].get(columnConfig.code),
				#'taskgroup_id': rowDataX['taskgroup.id'],
			}"""
			daystr = date.strftime('%a')
			ended = rowDataX['taskgroup.ended']

			if 1:
				if ended:
					bgColor = Color2('#383f45')
					if date == today:
						foregroundColor = Color2('#6eaa86')
					else:
						foregroundColor = Color2((127, 127, 127))
				elif date == today:
					# today's column
					bgColor = Color2('#3d7051')
				elif date > today and daystr not in ('Sat', 'Sun'):
					# the future
					bgColor = Color2('#2e3e4e')
				else:
					# the past
					bgColor = Color2('#3a637c')

			if daystr in ('Sat', 'Sun'):
				if ended:
					bgColor = bgColor.hsvChange(0, -35, 10)
				else:
					bgColor = bgColor.hsvChange(0, -70, -50)
			elif (date.month, date.day) in [(12, 25), (12, 26), (1, 1)]:
				bgColor = Color2('#2e3e4e').hsvChange(0, -70, -10)
			elif (date.month, date.day) in [ (12, 27), (12, 28), (12, 29), ]:
				bgColor = Color2('#2e3e4e').hsvChange(0, -20, -5)

		else:
			bgColor =  Color2('#214365')


		if not hours:
			cellConfig = {'value': 0, 'display': ''}
		else:
			cellConfig = {
				'value': hours,
				'display': _formatFloat(hours)
			}
		cellConfig['backgroundColor'] = bgColor
		cellConfig['foregroundColor'] = foregroundColor
		cellConfig['hello'] = 'tawopic-d0ehd0'

		return cellConfig

def _to_date(date):
	if isinstance(date, dt.datetime):
		return date.date()
	return date


if 1:
	import datetime as dt
	def toolTipSetter(item, colConfig, rowData, cellDataX):
		"""
		rowData looks like this:

{
 u'code': u'It - Qshot 3.5',
 'days': {'24-01-30': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-31': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-18': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-19': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-10': {'comment': u'', 'hours': 0.0, 'status': u'', 'id': 158242L}, '24-01-11': {'comment': u'', 'hours': 0.0, 'status': u'', 'id': 158243L}, '24-01-12': {'comment': u'', 'hours': 0.0, 'status': u'', 'id': 158244L}, '24-01-13': {'comment': u'', 'hours': 0.0, 'status': u'', 'id': 157142L}, '24-01-14': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-15': {'comment': u'', 'hours': 1.0, 'status': u'', 'id': 157509L}, '24-01-16': {'comment': u'', 'hours': 2.0, 'status': u'', 'id': 157960L}, '24-01-17': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-23': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-22': {'comment': u'', 'hours': 0, 'status': u'', 'id': 158777L}, '24-01-21': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-20': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-09': {'comment': u'', 'hours': 0.0, 'status': u'', 'id': 158241L}, '24-01-08': {'comment': u'', 'hours': 0.0, 'status': u'', 'id': 157125L}, '24-01-25': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-24': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-27': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-26': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-03': {'comment': u'', 'hours': 5.5, 'status': u'', 'id': 157139L}, '24-01-02': {'comment': u'', 'hours': 5.5, 'status': u'', 'id': 157138L}, '24-01-01': {'comment': u'', 'hours': 1.0, 'status': u'', 'id': 157120L}, '24-01-07': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-06': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-05': {'comment': u'', 'hours': 5.5, 'status': u'', 'id': 157141L}, '24-01-04': {'comment': u'', 'hours': 5.5, 'status': u'', 'id': 157140L}, '24-01-29': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}, '24-01-28': {'comment': u'', 'hours': 0, 'status': u'', 'id': None}}

 'entity_type': 'TaskWorkPivot',
 u'id': 1704L,
 'month': 1,
 u'project': {u'brand': u'',
              u'code': u'pipe',
              u'department': 1,
              u'id': 1546L,
              u'name': u'Pipeline / IT-Drift',
              u'status': u'Active',
              u'type': u'Qvisten'},
 u'step': u'',
 u'task': {u'asset_id': None,
           u'code': u'It - Qshot 3.5',
           u'id': 311086L,
           u'link_type': u'Qore',
           u'sequence_id': None,
           u'status': u'ip'},
 u'taskgroup': {u'category': u'It',
                u'category_number': u'49',
                u'ended': 0,
                u'label': u'Qshot 3.5',
                u'number': 492902L,
                u'projectname': u'pipe'},
 'taskgroup_id': 1704L,
 u'taskgroup_name': u'It - Qshot 3.5',
 u'taskgroupdefault_id': 1135L,
 'thumbnail': {'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/None/TaskGroupDefault/1135/thumbnail_320.png',
               u'thumbnail_sizes': [[320, 320]],
}, u'total': '26 h',
 u'total_days': '3.5 d',
 u'user': {'code': u'Jo', u'id': 15L, u'shortname': u'Jo', u'tb': 53L},
 u'user.id': 15L,
 u'user.shortname': u'Jo',
 u'user.tb': 53L,
 u'username': u'Jo',
 'year': 2024}


		"""
		try:
			rowData = rowData.__dict__ # type: ignore
		except:
			rowData = rowData # type: ignore

		datestr = dt.date(
			rowData[ck.tpiv_year], rowData[ck.tpiv_month], int(colConfig.code)
		).strftime('%y-%m-%d')

		"""for example

		{'comment': u'Incompetent refactor attempt, and fixing User Task list. Too soon. * Cleaning',
		'hours': 7.5,
		'id': 157130L,
		'status': u''}"""

		day = rowData[ck.tpiv_dates][datestr]
		if day['comment']:
			tooltip = day['comment'].replace(' * ', '\n*')
		else:
			tooltip = '-'
		return tooltip

def activityDataSetter(_, __, colConfig, rowData): # dataGetter
	#	    u'<span style="color:rgb(200,200,200)"> {project[name]}</span>'

	html = u'<b><font color=lightblue>%s</b></font>' % rowData['taskgroup']['label']
	if rowData['task']['link_type'] in ('Sequence', 'Asset'):
		html += (
			'<br><b><font color=lightgreen>%s</b></font>'
			%  '_'.join(rowData['task']['code'].split('_')[:-1])
	    .format(**rowData)
	)

	return {'value': html, 'display': html}
