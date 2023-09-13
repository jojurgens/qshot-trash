# coding: utf-8
from datetime import datetime

import qshot
from qshot import api
from qshot.qt import QtGui
import qshot.qt.qtwidgets2 as qtw
from qshot import odict, loggers
from qshot.api import GigaCache

import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_box_projex as sidebar_box_projex
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox


import sqlalchemy as sqa
import qshot.sql.model as m
from qshot.qsix import range2


def funky_sqla_select(columns, **filters):
	if not isinstance(columns, (list, tuple)):
		columns = [columns]
	select_columns = [getattr(m.Position, col) for col in columns]

	query = (sqa.select(select_columns)
			           .group_by(select_columns[0])
			           .order_by(select_columns[0]))

	for filter_column, value in filters.items():
		filter_column = getattr(m.Position, filter_column)
		query = query.where(filter_column==value)

	resultproxy = m.Skattefunn.session.execute(query)

	result = []
	for x in resultproxy:
		if x[0]:
			entry = {'code': x[0]}
			# procrastinating...
			icon = None
			if columns[-1] == 'project_id':
				if x[1]:
					project = api.ProjectCache.get(x['project_id'])
					icon = api.project.get_project_icon(project)
					#entry['icon'] = icon.QIcon if icon else qicons.shotgun.Project.QIcon
				if not icon:
					if 'kardemomme' in (x[0] or '').lower():
						icon = api.project.get_project_icon({'code': 'kardemommeby'})
					elif 'kutoppen' in (x[0] or '').lower():
						icon = api.project.get_project_icon({'code': 'kutoppen'})
					elif 'aukrust' in (x[0] or '').lower():
						icon = api.project.get_project_icon({'code': 'aukrust'})
					else:
						icon = qicons.shotgun.Project
				entry['icon'] = icon.QIcon
			result.append(entry)
	return result



class SideBar(sidebar.SideBar):
	page_type = qshot.constants.QCLOCK_DATA
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar(QClock)')

	def __init__(self, *args, **kwargs):
		self.getterArgs = None
		sidebar.SideBar.__init__(self, *args, **kwargs) # super

	def _boxConfig2018(self):
		pageConf = self.config_page

		bx18 = odict()

		bx18['projectname'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Projects',
			'dataGetter': lambda **xx: funky_sqla_select(['projectname', 'project_id'], **xx),
		    'boxSuper': 'ListFilterBox',
			'height': 200
		}

		#bx18['name'] = {
		#    'boxClass': sidebar_box_projex.XTreeFilterBox,
		#    'boxTitle': 'Roles',
		#	'dataGetter': lambda **xx: funky_sqla_select(['name'], **xx),
		#    'boxSuper': 'ListFilterBox',
		#	'height': 200
		#}

		bx18['rolename'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'BaseRole',
			'dataGetter': lambda **xx: funky_sqla_select(['rolename'], **xx),
		    'boxSuper': 'ListFilterBox',
			'height': 200,
			'boxCollapse': True
		}

		bx18['departmentname'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Department',
			'dataGetter': lambda **xx: funky_sqla_select(['departmentname'], **xx),
		    'boxSuper': 'ListFilterBox',
			'height': 200,
			'boxCollapse': True
		}

		bx18['username'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Users',
			'dataGetter': funky_sqla_select,
			'dataGetter': lambda **xx: funky_sqla_select('username', **xx),
		    'boxSuper': 'ListFilterBox',
			'height': 200
		}
		"""
		# too many whack dates in original Qore data, so hard coding years for now

		def years():
			start_end = m.Position.query(m.Position.start_date, m.Position.end_date)
			dates = []
			for row in start_end:
				dates.extend([x for x in row if x])
			years = sorted(set(x.year for x in dates))
			years.reverse()
			return [{'code': str(x)} for x in years]
		"""
		def years():
			yrs = range2(2018, 2022)
			yrs.reverse()
			return [{'code': str(x)} for x in range2(2018, 2022)]
			return yrs
		bx18['year'] = {
		    'boxClass': YearBox,
		    'boxTitle': 'Year',
			'dataGetter': lambda **xx: years(),
		    'boxSuper': 'ListFilterBox',
			'height': 100,
			'boxCollapse': True
		}
		return bx18

	def _afterSideBarBuild(self):
		self.populateBoxes()

	def populateBoxes(self, forceRefresh=False):
		# Experiment - same mothod exists in multiple places
		getterArgs = {}
		#if self.boxes.stuff.funnyOnly.isChecked():
		#	getterArgs['skattefunny'] = True
		#if self.boxes.stuff.hideIgnored.isChecked():
		#	getterArgs['ignore'] = False

		if self.getterArgs != getterArgs or forceRefresh:
			for box in self.boxes.values():
				if hasattr(box, '_populateXListFilterBox'):
					funky_sqla_select
					isinstance(box, sidebar_box_projex.XTreeFilterBox)
					box._populateXListFilterBox(**getterArgs)
		self.getterArgs = getterArgs

	def _emit_filters_changed(self, *x):
		self.populateBoxes()
		sidebar.SideBar._emit_filters_changed(self) # super

	def getSidebarFilters(self, caller=''): # overridden by task_sidebar
		from qshot.api import Keywords as kw

		filters = super(SideBar, self).getSidebarFilters(caller)
		if filters:
			conds = filters['conditions']['conditions'][0]['conditions']
		else:
			filters = {'conditions': {'conditions': [{'operator': 'all', 'conditions': []}]}} # trust me, this has been refactored in another branch
			conds = filters['conditions']['conditions'][0]['conditions']

		if filters=={'conditions': {'conditions': [{'conditions': [], 'operator': 'all'}]}}:
			# Sow everything when no ilters active
			# Tis loads
			return {'conditions': {'conditions': [{'conditions': [['id', 'is_not', -1]], 'operator': 'all'}]}}
		return filters


class YearBox(sidebar_box_projex.XTreeFilterBox):
	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		cond = super(YearBox, self).getCondition()
		kw = qshot.api.Keywords
		if cond:
			years = cond['conditions'][0][2]
			cond = {'_hello': u'YearBox234213',
					'conditions': [['start_date', kw.startswith, years],
								   ['end_date',   kw.startswith, years]],
					'operator': 'all'}
		return cond