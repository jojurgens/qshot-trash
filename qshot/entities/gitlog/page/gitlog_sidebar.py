import qshot.entities.skattefunn.page.skattefunn_sidebar as sb
from qshot.entities.skattefunn.page.skattefunn_sidebar import *
import qshot.entities.gitlog.page.gitlog_config as conf
from qshot.qsix import range2

class SideBar(sb.SideBar):
	page_type = 'GitLog'
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar(GitLog)')

	def __init__(self, *args, **kwargs):
		self.getterArgs = None
		sidebar.SideBar.__init__(self, *args, **kwargs) # super

	def _boxConfig2018(self):
		pageConf = self.config_page

		bx18 = odict()

		bx18['stuff'] = {
		    #'boxClass': sidebar_boxes.ListFilterBox,
		    'boxClass': Box_ComboFilters,
		    'boxTitle': 'Stuff',
			'boxHeight': 80 # not height!
		}
		def getData(data):
			# extra data being inserted here. probly by toolbar combo somewhere
			# deal with it later
			return [x for x in data if x]

		bx18['repo'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Repository',
			'dataGetter': lambda: getData(conf.REPOS),
		    'showFilterBar': False,
		    'boxSuper': 'ListFilterBox',
			'height': 250,
		    'width': 190
		}

		bx18['author'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Author',
			'dataGetter': lambda: getData(conf.AUTHORS),
		    'boxSuper': 'ListFilterBox',
		    'showFilterBar': False,
			'height': 300
		}
		return bx18

	def _afterSideBarBuild(self):
		self.populateBoxes()

	def populateBoxes(self, forceRefresh=False):
		# Experiment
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


class Box_ComboFilters(sidebar_box2.ComboFilterBox):
	#def buildBox(self):
	#	sidebar_box2.ComboFilterBox.buildBox(self)
    #
	#	self.hideIgnored = qtw.CheckBox(self, 'Hide Ignored',
	#									checked = True,
	#	                                clicked = self.signal_boxChanged_2018,
	#	                                parentLayout = self.mainLayout)
    #
	#	self.funnyOnly = qtw.CheckBox(self, 'Only Show GitLog Entries',
	#	                              clicked = self.signal_boxChanged_2018,
	#	                              parentLayout = self.mainLayout)
    #
	def _getFilterRowConfigs(self):
		"""Config for what combos to show in box"""
		import calendar
		months = []
		for i in range2(1, 13):
			months.append({
			    'code': i,
			    'name': calendar.month_name[i],
			    'shortName': calendar.month_abbr[i].lower()
			})
		filterRowConfigs = [{
		    'code': 'year',
		    'label': 'Year',
		    'operator': ['is','is_not'],
		    'values': [{'code': 2022, 'name': '2022'},
		               {'code': 2021, 'name': '2021'}],
		},{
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

##	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
##		monthCondition = sidebar_box2.ComboFilterBox.getCondition(self, caller, ignore, returnEmpty)
##
##		if monthCondition:
##			operator = monthCondition['conditions'][0][1]
##			# only doing one month for now
##			month =  monthCondition['conditions'][0][2][0]['code']
##			cond = {'_hello': u'asqdqwer2r2',
##			        'conditions': [['date', 'larger_or_equal', '2021-%02d-01 00:00:00' % month],
##			                       ['date', 'smaller_or_equal', '2021-%02d-31 23:59:59' % month]],
##			        'operator': 'all'}
##			return cond
##		return {}

	def appPrefs_boxApplyState(self, *args, **kwargs): # self._appPrefsPassToBox, self.objectName()
		self._appPrefsPassToBox['year'] = {
		    'code': u'year',
		    'enabled': True,
		    'operator': u'is',
		    'value': ['2022']
		}
		super(Box_ComboFilters, self).appPrefs_boxApplyState(*args, **kwargs)
