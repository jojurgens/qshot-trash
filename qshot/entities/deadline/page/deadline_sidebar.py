import qshot
import qshot.constants as c
import qshot.config as CONFIG
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
from qshot.entities.shot.page.shot_sidebar import *
import qshot.entities.shot.page.shot_sidebar as shot_sidebar
import qshot.config.tasks as config_tasks
import qshot.sql.helpers as sqh
from qshot.entities.deadline.page import deadline_sidebar_boxes
from qshot.entities.deadline.page import scratch as render_scratch
from qshot.entities.deadline.page import sidebar_query

from qshot import loggers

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
			'boxClass': deadline_sidebar_boxes.StatusBox,
			'entity_type': 'Deadline',
			'projectname': pageConf['projectname'],
			'objectName': self.objectName()+'/deadStuff',
			'boxTitle': 'Status/Dates'}
		#----------------------------------------------------------------------

		#from . import _getRenderTypes
		#types = _getRenderTypes(self.config_page['project']['id'])
		self.renderTypes = [
		    {'code': '* All Renders', 'name': '* All Renders'},
		    {'code': '* All Full Renders', 'name': '* All Full Renders'}]
		#self.renderTypes.extend(types)

		bx18['rendertype'] = {
		    'boxClass': Box_RenderType,
		    'boxTitle': 'Render Type',
		    'boxHeight': 300,
		    'values': self.renderTypes,
		    'objectName': self.objectName()+'/rendertype',
		    'boxSuper': 'ListFilterBox'
		}
		#----------------------------------------------------------------------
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

	def getSidebarFilters(self, caller='?', resolveShots=None):
		return sidebar_query.build_filters(self, resolveShots=resolveShots)


class Box_RenderType(sidebar_box2.ListFilterBox):
	def __init__(self, *args, **kwargs):
		super(Box_RenderType, self).__init__(*args, **kwargs)


class Box_Step(sidebar_box2.ListFilterBox):
	def get_selected(self):
		slected = self.listWidget.selectedItems()
		return  [x.text() for x in slected]

##class Box_SeqList(sidebar_seqlist.Box_SeqList):
##	def getBoxFilters(self): # kind'a redundant
##		slected = self.getGuiValues()['selected']
##		if slected:
##			# Ugly hack alert - we need to use the shot ids, not the seq ids
##			import qshot.api.db as db
##			seq_ids = [x['id'] for x in slected]
##			querystr = ('SELECT id FROM Shot'
##			            ' WHERE sequence_id IN (%s) AND retired=0'
##			            % ','.join(map(str, seq_ids)))
##			shot_ids = [x['id'] for x in db.exec ute(querystr)]
##			return [['shot_id', 'is', shot_ids]]
##		return []
	def getSidebarFilters(self, caller='?'):
		standardFilters = self.get_standard_filters(caller)
		deadline_filters = self.boxes[c.sb_deadline_stuff].getBoxFilters()
		filters = queries.build_filters(projectname=self.config_page.projectname,
										text = standardFilters.get('text'),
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