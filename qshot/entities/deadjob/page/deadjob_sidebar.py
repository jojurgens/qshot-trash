import qshot
from qshot import odict, constants as c
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
if 'dev' in __file__.lower():
	import qshot.gui.sidebar.sidebar_seqlist2 as sidebar_seqlist
else:
	import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.entities.shot.page.shot_sidebar as shot_sidebar
from qshot.entities.deadjob.page import deadjob_sidebar_boxes
from qshot.entities.deadjob import deadjob_queries as queries
from qshot import loggers

TASK_FILTERS = False

class SideBar(shot_sidebar.SideBar):
	page_type = 'Qube'
	_log = loggers.getLogger(__name__+'SideBar')

	def _boxConfig2018(self):
		pageConf = self.config_page

		bx18 = odict()
		bx18['seqlist'] = {'boxClass': sidebar_seqlist.Box_SeqList,
		                   'boxTitle': 'Sequence'}
		#----------------------------------------------------------------------

		bx18[c.sb_deadline_stuff] = {
			'boxClass': deadjob_sidebar_boxes.DeadBox,
			'entity_type': 'Deadline',
			'projectname': pageConf['projectname'],
			'objectName': self.objectName()+'/deadStuff',
			'boxTitle': 'Status/Dates'}
		#----------------------------------------------------------------------
		if TASK_FILTERS:
			bx18[c.sb_tasks] = {
				'boxClass': sidebar_box2.TaskFilterBox,
				'entity_type': 'DeadJob',
				'projectname': self.projectname,
				'objectName': self.objectName()+'/box/TaskFilters',
				'boxSuper': 'sidebar.Box',
				'boxTitle': 'Tasks'
			}

		boxCollapse = self.sideBarPrefs.get(c.sidebar_boxCollapsed, [])
		for code, conf in bx18.items():
			conf['boxCode'] = code
			conf['boxCollapse'] = code in boxCollapse
		return bx18

	def _addItems2018(self):
		super(SideBarGui, self)._addItems2018()
		listWidget = self.boxes['rendertype'].listWidget
		listWidget.selectByValue(None, [x for x in listWidget.values
		                                if x.startswith('render')],
		                         blockSignals=True, emitSignals=False)
		with qshot.qt.BlockAppSignals():
			self.boxes[c.sb_deadline_stuff].gui.w_status_running.setChecked(True)

	def getSidebarFilters(self, caller='?'):
		standardFilters = self.get_standard_filters(caller)
		deadline_filters = self.boxes[c.sb_deadline_stuff].getBoxFilters()
		filters = queries.build_filters(projectname=self.config_page.projectname,
										text = standardFilters.get('text_search'),
										#tasks = self.boxes[c.sb_tasks].getCondition(),
										sequences = [x['code'] for x in
													 self.boxes['seqlist'].content.selectedEntities()],
										**deadline_filters)
		if deadline_filters['enable_limit']:
			filters['limit'] = deadline_filters['limit']

		return filters
"""
if __name__ == '__main__':
	import qshot
	sidebar._demo(SideBar, qshot.sdict(**{'projectname': 'kutoppen',
	                                      'project': {'code':'kutoppen','id':999,
	                                                  'technique':'3d'},
	                                      'name':'kutoppen',
	                                      'page_type':'Shot'}),
		          )
"""