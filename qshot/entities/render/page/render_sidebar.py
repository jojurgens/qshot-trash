import qshot
import qshot.config as CONFIG
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
from qshot.entities.shot.page.shot_sidebar import *
import qshot.entities.shot.page.shot_sidebar as shot_sidebar
import qshot.config.tasks as config_tasks
import qshot.entities.render.page.scratch as render_scratch
import qshot.sql.helpers as sqh
import qshot.entities.shot.page.shot_sidebar_qube as qubebox
from qshot.entities.render.page import _getRenderTypeIcon

import qshot.loggers2 as loggers
_LOGNAME = loggers.getLogName(__file__)

class SideBar(shot_sidebar.SideBar):
	page_type = 'Render'
	_log = loggers.getLogger(_LOGNAME+'SideBar')

	def _boxConfig2018(self):
		pageConf = self.config_page

		bx18 = odict()
		bx18['seqlist'] = {'boxClass': sidebar_seqlist.Box_SeqList,
		                   'boxTitle': 'Sequence'}
		#----------------------------------------------------------------------
		bx18['qube'] = {'boxClass': qubebox.Box_Qube,
		                'entity_type': 'Render',
		                'projectname': pageConf['projectname'],
		                'objectName': self.objectName()+'/qube',
		                'boxTitle': 'Qube'}
		#----------------------------------------------------------------------
		types = sqh.execute(('SELECT rendertype FROM Renderjob'
		                     ' WHERE project_id=%i GROUP BY rendertype')
		                    % self.config_page['project']['id'])
		types = sorted([x['rendertype'] for x in types
		                if x['rendertype'] not in ('', 'qshot', 'movie','rvio')])
		self.renderTypes = [
		    {'name': '* All Renders'},
		    {'name': '* All Full Renders'}]
		for typ in types:
			self.renderTypes.append({'name':typ,
			                         'icon': _getRenderTypeIcon(typ)})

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
			self.boxes['qube'].gui.w_status_running.setChecked(True)

	def getSidebarFilters(self, caller='?', resolveShots=None):
		return render_scratch.getfuckingQubeFilters(self, resolveShots=resolveShots)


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
##			shot_ids = [x['id'] for x in db.execute(querystr)]
##			return [['shot_id', 'is', shot_ids]]
##		return []

if __name__ == '__main__':
	import qshot
	sidebar._demo(SideBar, qshot.sdict(**{'projectname': 'kutoppen',
	                                      'project': {'code':'kutoppen','id':999,
	                                                  'technique':'3d'},
	                                      'name':'kutoppen',
	                                      'page_type':'Shot'}),
		          )