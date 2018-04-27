from qshot import odict
from qshot import constants as c
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.entities.shot.page.shot_sidebar as shot_sidebar
import qshot.config_tasks as config_tasks
import qshot.loggers as loggers


class SideBarGui(shot_sidebar.SideBarGui):

	def _boxConfig2018(self):
		self._debug2('')
		DADDY = self.DADDY
		pageConf = self.config_page

		bx18 = odict()

		import qshot.gui.sidebar.sidebar_seqlist as sb
		bx18['seqlist'] = {'boxClass': sb.Box_SeqList,
		                   'boxTitle': 'Sequence'}

		steps3 = config_tasks.get_steps3('Shot', self.config_page['projectname'], playable=True)
		if self.config_page['project']['code'] == 'solan2':
			steps3 = [(st.name, st.icon) for st in steps3 if st.code in ('animatic','shoot','comp')]
		else:
			steps3 = [(st.name, st.icon) for st in steps3]

		bx18['step'] = {
		    'boxClass': Box_Step,
		    'boxTitle': 'Steps',
		    #'what': 'step',
		    'objectName': self.DADDY.objectName()+'/box/step',
		    'values': steps3,
		    'boxSuper': 'ListFilterBox'
		}
		statuses = config_tasks.get_statuses('Movie', '')
		statuses = [(st.name, st.icon) for st in statuses]

		bx18['status'] = {
		    'boxClass': Box_Status,
		    'boxTitle': 'Status',
		    'objectName': self.DADDY.objectName()+'/box/status',
		    'values': statuses,
		    'boxSuper': 'ListFilterBox'
		}
		boxCollapse = self.appPrefs_sidebarSavedSettings.get(c.sidebar_boxCollapsed, [])
		for code, conf in bx18.items():
			conf['boxCode'] = code
			conf['boxCollapse'] = code in boxCollapse
		return bx18

class SideBar(shot_sidebar.SideBar):
	page_type = 'Movie'
	_guiClass = SideBarGui
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Movie)')

	def getSidebarFilters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		return filters
##		if filters.get('custom_search_filter', None):
##			return filters
##		def make_condition(clauses):
##			if clauses:
##				return {
##				    'operator': 'all',
##				    'uid': 'shutup',
##				    'hello': '30e3j30-'+str(self),
##				    'conditions':  clauses}
##			return {}
##
##		condition_groups = []
##
##		sequences = self.boxes['seqlist'].content.selectedEntities()
##		sequences = [x['code'] for x in sequences]
##		if sequences:
##			condition_groups.append(
##			    make_condition([['seqname', 'is', sequences]]))
##
##		statuses = self.boxes['status'].get_selected()
##		if statuses:
##			condition_groups.append(
##			    make_condition([['status','is',statuses]]))
##
##		steps = self.boxes['step'].get_selected()
##		if steps:
##			condition_groups.append(
##			    make_condition([['step','is',steps]]))
##
##		filters = {}
##		if condition_groups:
##			_project_id = self.config_page['project']['id']
##			cond = make_condition([['project_id','is',[_project_id]]])
##			condition_groups.append(cond)
##			filters['conditions'] = make_condition(condition_groups)
##		return filters



class Box_Status(sidebar_box2.ListFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Status')

	def get_selected(self):
		statuses = self.listWidget.selectedItems()
		statuses = [config_tasks.STATUSES.get(x.text()) for x in statuses]
		statuses = [x.code for x in statuses]
		return statuses



class Box_Step(sidebar_box2.ListFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Step')

	def get_selected(self):
		slected = self.listWidget.selectedItems()
		return  [x.text() for x in slected]

if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )
