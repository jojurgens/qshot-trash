# -*- coding: utf-8 -
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

import qshot
import qshot.config_tasks as config_tasks
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2


class SideBarGui(sidebar.SideBarGui):
	def _boxConfig2018(self):

		# STATUS
		statuses = config_tasks.get_statuses('Version', self.config_page['projectname'])
		statuses = [(st.name, st.icon) for st in statuses]

		bx18[c.sbv_status] = {
		    'boxClass': StatusBox,
		    'values': statuses,
		    'boxSuper': 'ListFilterBox'
		}
		self.setBoxDefaults(bx18)
		return bx18


class SideBar(sidebar.SideBar):
	page_type = 'PlayItem'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(PlayItem)')

	def getSidebarFilters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		if filters.get('custom_search_filter', None):
			return filters

		def make_condition(clauses):
			if clauses:
				return {
				    'operator': 'all',
				    'hello': '2fo22-'+str(self),
				    'conditions':  clauses}
			return {}

		playlist_ids = [x['id'] for x in
		                self.boxes['playlist'].listWidget.selectedShitBang()]
		_project_id = self.config_page['project']['id']
		if playlist_ids:
			filters['conditions'] = make_condition([
			    ['project_id','is',[_project_id]],
			    ['playlist_id', 'is', playlist_ids]])
			filters['HACK-playlist_id'] = playlist_ids[0]
		else:
			return []
		return filters

class StatusBox(sidebar_box2.ListFilterBox):

	def buildBox(self):
		super(StatusBox, self).buildBox()
		self.hidePurgedCheckbox = QtGui.QCheckBox('Hide purge/omit')
		self.mainLayout.addWidget(self.hidePurgedCheckbox)
		self.hidePurgedCheckbox.clicked.connect(
		    lambda *x: self.signal_box_changed_2015.emit())

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		statuses = [config_tasks.STATUSES.get(x.text()).code \
			        for x in self.listWidget.selectedItems()]
		if statuses:
			#23796 OMT OMIT
			for i, st in enumerate(statuses):
				if st == 'Omit':
					statuses[i] = 'omt'
			if statuses:
				return ['status','is', statuses]
			elif not statuses and hasattr(self, 'hidePurgedCheckbox')\
			   and self.hidePurgedCheckbox.isChecked():
				return ['status','is_not', ['purge','purged']]

##		tags = self.listWidget.selectedItems()
##		tags = [x.text() for x in tags]
##		if tags:
##			return {
##	            'operator': 'all',
##	            '_hello': '302ui202',
##	            'conditions': ['tagstr','is',tags]
##	        }
##		return {}

	def saveBoxSettings(self, caller=''): # version.Status
		settings = {'hide_purged': self.hidePurgedCheckbox.isChecked()}
		super(StatusBox, self).saveBoxSettings(caller='StatusBox.saveBoxSettings',
		                                       settings=settings)

	@qshot.swallow
	def applyBoxSettings(self): # version.Status
		super(StatusBox, self).applyBoxSettings()
		qshot.RAISE_HELL('applyBoxSettings')
		settings = self.boxSettings()
		if 'hide_purged' in settings:
			qth.setValue(self.hidePurgedCheckbox, settings['hide_purged'], True)