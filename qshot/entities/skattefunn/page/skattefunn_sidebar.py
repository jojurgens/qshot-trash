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
import qshot.gui.sidebar.datefilterbox.old_datebox as sidebar_datebox
import qshot.apps.fmsync.filemaker as fm
import qshot.entities.skattefunn.page.skattefunn_config as skattefunn_config


import sqlalchemy as sqa
import qshot.sql.model as m
from qshot.qsix import range2


def funky_sqla_select(columns, **filters):
	if not isinstance(columns, (list, tuple)):
		columns = [columns]
	select_columns = [getattr(m.Skattefunn, col) for col in columns]

	query = (sqa.select(select_columns)
			           .group_by(select_columns[0])
			           .order_by(select_columns[0]))

	filters['year'] = 2022
	for filter_column, value in filters.items():
		filter_column = getattr(m.Skattefunn, filter_column)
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
	page_type = 'Skattefunn'
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar(Skattefunn)')

	def __init__(self, *args, **kwargs):
		self.getterArgs = None
		sidebar.SideBar.__init__(self, *args, **kwargs) # super

	def _boxConfig2018(self):
		pageConf = self.config_page

		bx18 = odict()

		bx18['stuff'] = {
		    #'boxClass': sidebar_box2.ListFilterBox,
		    'boxClass': Box_ComboFilters,
		    'boxTitle': 'Stuff',
			'boxHeight': 180
		}

		bx18['projectname'] = {
		    #'boxClass': sidebar_box2.ListFilterBox,
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Project',
			'dataGetter': lambda **xx: funky_sqla_select(['projectname', 'project_id'], **xx),
			#'entity_type': 'Skattefunn',
			#'column': 'projectname',
		    'boxSuper': 'ListFilterBox',
			'height': 200
		}

		bx18['hrs_label'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Activity',
			'dataGetter': lambda **xx: funky_sqla_select('hrs_label', **xx),
		    'boxSuper': 'ListFilterBox',
			'height': 200
		}

		bx18['username'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Users',
			'dataGetter': funky_sqla_select,
			'dataGetter': lambda **xx: funky_sqla_select('username', **xx),
		    'boxSuper': 'ListFilterBox',
			'height': 300
		}
		return bx18

	def _afterSideBarBuild(self):
		self.populateBoxes()

	def populateBoxes(self, forceRefresh=False):
		# Experiment
		getterArgs = {}
		if self.boxes.stuff.funnyOnly.isChecked():
			getterArgs['skattefunny'] = True
		if self.boxes.stuff.hideIgnored.isChecked():
			getterArgs['ignore'] = False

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


class Box_ComboFilters(sidebar_box2.ComboFilterBox):
	def __init__(self, *args, **kwargs):
		sidebar_box2.ComboFilterBox.__init__(self, *args, **kwargs)
		self.gitLog = None
		self.gitLogSelection = None

	def _getFilterRowConfigs(self):
		"""Config for what combos to show in box"""
		filterRowConfigs = []
		filterRowConfigs.append({
		    'code': 'skatteproject',
		    'label': u'SkatteProject',
		    'operator': ['is','is_not'],
		    'values': ['batch', 'realtime', 'BASJ?', 'REALLY?']
		})

		# Delmål
		activities = []
		for code, shortname, name in skattefunn_config.NAMES:
			pixmap = QtGui.QPixmap(12, 12)
			pixmap.fill(QtGui.QColor(skattefunn_config.COLORS[code][0]));
			icon = QtGui.QIcon()
			icon.addPixmap(pixmap)
			activities.append({
				'code': code,
				'icon': icon
			})
		filterRowConfigs.append({
		    'code': 'skatteactivity',
		    'label': u'Delmål',
		    'operator': ['is','is_not'],
		    'values': activities
		})


		# Year combo
		filterRowConfigs.append({
		    'code': 'year',
		    'label': 'Year',
		    'operator': ['is','is_not'],
		    'values': [{'code': 2022, 'name': '2022'},
		               {'code': 2021, 'name': '2021'}],
		})

		# Month combo
		import calendar
		months = []
		for i in range2(1, 13):
			months.append({
			    'code': i,
			    'name': calendar.month_name[i],
			    'shortName': calendar.month_abbr[i].lower()
			})
		filterRowConfigs.append({
		    'code': 'month',
		    'label': 'Month',
		    'operator': ['is','is_not'],
		    'values': months
		})

		for entry in filterRowConfigs:
			# Searching for records with or without given values is too hard on Asset search
			entry['anyNoneClauses'] = False
		self._applyRowDefaults(filterRowConfigs)
		return filterRowConfigs

	def buildBox(self):
		sidebar_box2.ComboFilterBox.buildBox(self)

		self.hideIgnored = qtw.CheckBox(self, 'Hide Ignored',
										checked = True,
		                                clicked = self.signal_boxChanged_2018,
		                                parentLayout = self.mainLayout)

		self.funnyOnly = qtw.CheckBox(self, 'Only Show Skattefunn Entries',
		                              clicked = self.signal_boxChanged_2018,
		                              parentLayout = self.mainLayout)


		import qshot.qt.widgets as widgets
		widgets.createCommandButton(self.mainLayout, "Filter by Git Log",
									self.babababa,
									ima.icon2('github'),
									flat=False,
									objectName=self.objectName()+'/showGItLogWIndow')

	def babababa(self):
		if not self.gitLog:
			from qshot.application import EntityWindow

			from qshot.entities.gitlog.page import gitlog_page as page
			self.gitLog = EntityWindow.launch(page.Page, parent=None, width=900, height=1000, hideOnClose=True)
			self.gitLog.page.pageGrid.signal_afterGridSelectionChanged.connect(self.gitLogSelectionChanged)

		self.gitLog.show()
		self.gitLog.raise_()

	def gitLogSelectionChanged(self, args):
		self.gitLogSelection = args['selectedRowsData']
		self.signal_boxChanged_2018.emit()

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		cond = sidebar_box2.ComboFilterBox.getCondition(self, caller, ignore, returnEmpty)

		hideIgnored = self.hideIgnored.isChecked()
		funnyOnly = self.funnyOnly.isChecked()
		if not cond:# and (hideIgnored or funnyOnly):
			cond = {'conditions': [], 'operator': 'all'}

		if cond and cond['conditions'] and len(cond['conditions'][0][2])>1:
			# Some kind'a bug when selecting multiple months - something to do with the old bobby hack
			# To painful to try to explain... I believe this is fixed in 3.8
			months = [x['code'] for x in cond['conditions'][0][2]]
			cond['conditions'][0][2] = months

		if self.hideIgnored.isChecked():
			cond['conditions'].append(['ignore', 'is', False])

		if self.funnyOnly.isChecked():
			cond['conditions'].append(['skattefunny', 'is', True])

		if self.gitLogSelection:
			date = self.gitLogSelection[0]['date']
			cond['conditions'].append(['date', 'is', date.strftime('%Y-%m-%d')])

		if cond == {'conditions': [], 'operator': 'all'}:
			return {}
		return cond

	def appPrefs_boxApplyState(self, *args, **kwargs): # self._appPrefsPassToBox, self.objectName()
		self._appPrefsPassToBox['year'] = {
		    'code': u'year',
		    'enabled': True,
		    'operator': u'is',
		    'value': ['2022']
		}
		super(Box_ComboFilters, self).appPrefs_boxApplyState(*args, **kwargs)
