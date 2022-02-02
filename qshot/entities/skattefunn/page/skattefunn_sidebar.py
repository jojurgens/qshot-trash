from qsix import *
import qshot
from qshot.qt import QtGui
import qshot.qt.qtwidgets2 as qtw
from qshot import odict, loggers
from qshot.api import GigaCache
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_box_projex as sidebar_box_projex
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox
import qshot.apps.fmsync.filemaker as fm


class SideBar(sidebar.SideBar):
	page_type = 'Skattefunn'
	_log = loggers.getLogger('qshot.SIDEBAR.SideBar(Skattefunn)')

	def _boxConfig2018(self):
		pageConf = self.config_page

		bx18 = odict()

		bx18['stuff'] = {
		    #'boxClass': sidebar_box2.ListFilterBox,
		    'boxClass': Box_ComboFilters,
		    'boxTitle': 'Stuff',
			'boxHeight': 80 # not height!
		}

		bx18['project'] = {
		    #'boxClass': sidebar_box2.ListFilterBox,
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Project',
		    'values': GigaCache.get_columnvalues('Skattefunn', 'project'),
		    'boxSuper': 'ListFilterBox',
			'height': 200
		}

		bx18['ac_label'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Activity',
		    'values': GigaCache.get_columnvalues('Skattefunn', 'ac_label'),
		    'boxSuper': 'ListFilterBox',
			'height': 300
		}

		bx18['username'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Users',
			'values': GigaCache.get_columnvalues('Skattefunn', 'username'),
		    'boxSuper': 'ListFilterBox',
			'height': 300
		}
		return bx18

	def getSidebarFilters(self, caller=''): # overridden by task_sidebar
		from qshot.api import Keywords as kw

		filters = super(SideBar, self).getSidebarFilters(caller)
		if filters:
			conds = filters['conditions']['conditions'][0]['conditions']
		else:
			filters = {'conditions': {'conditions': [{'operator': 'all', 'conditions': []}]}} # trust me, this has been refactored in another branch
			conds = filters['conditions']['conditions'][0]['conditions']
		if filters=={'conditions': {'conditions': [{'conditions': [], 'operator': 'all'}]}}:
			#qshot.RAISE_HELL('empty conditions')
			return {}
		return filters


class Box_ComboFilters(sidebar_box2.ComboFilterBox):
	def buildBox(self):
		sidebar_box2.ComboFilterBox.buildBox(self)

		self.hideIgnored = qtw.CheckBox(self, 'Hide Ignored',
		                                clicked = self.signal_boxChanged_2018,
		                                parentLayout = self.mainLayout)

		self.funnyOnly = qtw.CheckBox(self, 'Only Show Skattefunn Entries',
		                              clicked = self.signal_boxChanged_2018,
		                              parentLayout = self.mainLayout)

	def _getFilterRowConfigs(self):
		"""Config for what combos to show in box"""
		import calendar
		months = []
		for i in range(1, 13):
			months.append({
			    'code': i,
			    'name': calendar.month_name[i],
			    'shortName': calendar.month_abbr[i].lower()
			})
		filterRowConfigs = [{
		    'code': 'month',
		    'label': 'Month',
		    'operator': ['is','is_not'],
		    'values': months
		}]

		for entry in filterRowConfigs:
			# Searching for records with or without given values is too hard on Asset search
			entry['anyNoneClauses'] = False
		self._applyRowDefaults(filterRowConfigs)
		return filterRowConfigs

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		cond = sidebar_box2.ComboFilterBox.getCondition(self, caller, ignore, returnEmpty)
		#if monthCondition and len(monthCondition['conditions'][0][2])>1:
		#	months = [x['code'] for x in cond['conditions'][0][2]]
		#	monthCondition = {'comditions': [['month', 'is', ]]}

		hideIgnored = self.hideIgnored.isChecked()
		funnyOnly = self.funnyOnly.isChecked()
		if not cond and (hideIgnored or funnyOnly):
			cond = {'conditions': [], 'operator': 'all'}

		if cond and len(cond['conditions'][0][2])>1:
			# Some kind'a bug when selecting multiple months - something to do with the old bobby hack
			# To painful to try to explain... I believe this is fixed in 3.8
			months = [x['code'] for x in cond['conditions'][0][2]]
			cond['conditions'][0][2] = months

		if self.hideIgnored.isChecked():
			cond['conditions'].append(['ignore', 'is', False])

		if self.funnyOnly.isChecked():
			cond['conditions'].append(['skattefunny', 'is', True])

		return cond