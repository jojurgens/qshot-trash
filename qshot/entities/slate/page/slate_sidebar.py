from qshot import odict
from qshot import constants as c
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.entities.shot.page.shot_sidebar as shot_sidebar # @import_error_wtf 2019-10-10
import qshot.config.tasks as config_tasks
import qshot.loggers2 as loggers
import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist

class SideBar(shot_sidebar.SideBar):
	page_type = 'Slate'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Movie)')

	def _boxConfig2018(self):
		self._debug2('')
		pageConf = self.config_page

		bx18 = odict()

		bx18['seqlist'] = {'boxClass': Box_SlateSeqList,
		                   'boxTitle': 'Sequences'}

		statuses = config_tasks.get_statuses('Slate', '')
		statuses = [(st.name, st.icon) for st in statuses]

		bx18['status'] = {
		    'boxClass': Box_Status,
		    'boxTitle': 'Status',
		    'objectName': self.objectName()+'/box/status',
		    'values': statuses,
		    'boxSuper': 'ListFilterBox'
		}

		import qshot.api.requests as requests
		tags = requests._sidebar_get_stuff('Slate', 'tagstr', self._projectname)
		bx18['tagstr'] = {
		    'boxClass': sidebar_box2.TagFilterBox,
		    'objectName': self.objectName()+'/box/tags',
		    'values': tags,
		    'maximumHeight': 150,
		    'boxTitle': 'Tags',
		    'boxSuper': 'ListFilterBox'
		}

		import qshot.api.requests as requests
		values = requests._sidebar_get_stuff('Slate', 'moco', self._projectname)
		bx18['moco'] = {
		    'boxClass': sidebar_box2.TagFilterBox,
		    'objectName': self.objectName()+'/box/moco',
			'showNadaBox': False,
			'values': ('Yes', 'No'),
		    'boxHeight': 20,
		    'boxTitle': 'Moco',
		    'boxSuper': 'ListFilterBox'
		}

		bx18['focal_length'] = {
		    'boxClass': sidebar_box2.TagFilterBox,
			'showNadaBox': False,
		    'objectName': self.objectName()+'/box/focal_length',
		    'values': map(str, [14, 18, 20, 24, 28, 35, 45, 50, 55, 85, 105, 135]),
		    'boxHeight': 50,
		    'boxTitle': 'focal_length',
		    'boxSuper': 'ListFilterBox'
		}

		boxCollapse = self.sideBarPrefs.get(c.sidebar_boxCollapsed, [])
		for code, conf in bx18.items():
			conf['boxCode'] = code
			conf['boxCollapse'] = code in boxCollapse
		return bx18

	def getSidebarFilters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		if filters.get('custom_search_filter', None):
			return filters
		def make_condition(clauses):
			if clauses:
				return {
				    'operator': 'all',
				    'hello': '30e3j30-'+str(self),
				    'conditions':  clauses}
			return {}

		condition_groups = []

		# ugly seq hack: Must use names - for some reason
		sequences = self.boxes['seqlist'].getBoxFilters()
		if sequences:
			condition_groups.append(make_condition(sequences))

		statuses = self.boxes['status'].get_selected()
		if statuses:
			condition_groups.append(
			    make_condition([['status','is',statuses]]))

		for tagBox in ('tagstr', 'moco', 'focal_length'):
			if self.boxes[tagBox].hasFilters():
				cond = self.boxes[tagBox].getCondition()
				if cond['conditions'][0]=='focal_length':
					value = map(int, cond['conditions'][2])
					cond['conditions'][2] = value
				elif cond['conditions'][0]=='moco':
					value = [{'Yes': True, 'No': False}[cond['conditions'][2][0]]]
					cond['conditions'][2] = value
				condition_groups.append(cond)
				print condition_groups[-1]

		filters = {}
		if condition_groups:
			_project_id = self.config_page['project']['id']
			cond = make_condition([['project_id','is',[_project_id]]])
			condition_groups.append(cond)
			filters['conditions'] = make_condition(condition_groups)
		return filters


class Box_SlateSeqList(sidebar_seqlist.Box_SeqList):

	def getBoxFilters(self): # kind'a redundant
		slected = self.getGuiValues()['selected']
		if slected:
			return [['seqnames', 'contains', [x['code'] for x in slected]]]
		return []

class Box_Status(sidebar_box2.ListFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Status')

	def get_selected(self):
		statuses = self.listWidget.selectedItems()
		statuses = [config_tasks.STATUSES.get(x.text()) for x in statuses]
		statuses = [x.code for x in statuses]
		return statuses

class Box_Lens(sidebar_box2.ListFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Layer')

	def get_selected(self):
		slected = self.listWidget.selectedItems()
		return  [x.text() for x in slected]


if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )
