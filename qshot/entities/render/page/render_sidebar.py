import qshot
import qshot.gui.pages.sidebar as sidebar
import qshot.gui.pages.sidebar_box1 as sidebar_box1
from qshot.entities.shot.page.shot_sidebar import *
import qshot.entities.shot.page.shot_sidebar as shot_sidebar
import qshot.config_tasks as config_tasks
import qshot.entities.render.page.scratch as render_scratch
import qshot.sql.helpers as sqh
import qshot.entities.shot.page.shot_sidebar_qube as qubebox

import qshot.config as CONFIG
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

class SideBarGui(shot_sidebar.SideBarGui):
	_log = loggers.register_logger(_LOGNAME+'SideBar')

	def _boxConfig2018(self):

		bx18 = odict()
		bx18['seqlist'] = {'boxClass': sidebar_seqlist.Box_SeqList,
		                   'boxTitle': 'Sequence'}

		bx18['qube'] = {'boxClass': qubebox.Box_Qube,
		                'entity_type': 'Render',
		                'projectname': DADDY._projectname,
		                'objectName': DADDY._WIDGETNAMEX+'/QubeBox',
		                'boxTitle': 'Qube'}


		rendertypes = sqh.execute(('SELECT rendertype FROM Renderjob'
		                           ' WHERE project_id=%i GROUP BY rendertype')
		                          % self.config_page['project']['id'])
		rendertypes = sorted([x['rendertype'] for x in rendertypes
		                      if x['rendertype'] not in ('', 'qshot', 'movie','rvio')])

##		tbox = Box_RenderType(self, 'rendertype',
##		                      self._WIDGETNAMEX+'/box/rendertype',
##		                      rendertypes, setHeightFromItemCount=True)

		bx18['rendertype'] = {
		    'boxClass': Box_RenderType,
		    'boxTitle': 'Render Type',
		    'values': rendertypes,
		}
		return bx18
##		self.boxes['rendertype'] = tbox
##		self.accordions['rendertype'] = ADD('rendertype', 'Render Type', tbox, False)
##
##		self.boxes['seqlist'].content.clearSelection(blockSignals=True)
##		qbox.gui.w_status_running.setChecked(True)
##		qbox.gui.w_status_pending.setChecked(True)
##
##		tbox.listWidget.selectByValue(None, [x for x in rendertypes if x.startswith('render')],
##		                              blockSignals=True, emitSignals=False)

	def _addItems2018(self):

class SideBar(shot_sidebar.SideBar):
	page_type = 'Render'

##	def _addItems(self, seqlist_height=120):
##		self._debug2('')
##		ADD = self.gui.accordion_widget.addItem
##
##		#self._settings = self.get_saved_settings()
##
##		from qshot.lib.dicts import odict
##		self.boxes = self.gui.boxes
##
##		self.boxes.seqlist = ('seqlist', 'Sequence')
##		self._add_box('seqlist', 'Sequence')
##
##		qbox = self.boxes['qube'] = qubebox.Box_Qube(self)
##		self.accordions['qube'] = ADD('qube', 'Qube', qbox, False)
##
##
##		rendertypes = sqh.execute(('SELECT rendertype FROM Renderjob'
##		                           ' WHERE project_id=%i GROUP BY rendertype')
##		                          % self.config_page['project']['id'])
##		rendertypes = sorted([x['rendertype'] for x in rendertypes
##		                      if x['rendertype'] not in ('', 'qshot', 'movie','rvio')])
##
##		tbox = Box_RenderType(self, 'rendertype',
##		                      self._WIDGETNAMEX+'/box/rendertype',
##		                      rendertypes, setHeightFromItemCount=True)
##		self.boxes['rendertype'] = tbox
##		self.accordions['rendertype'] = ADD('rendertype', 'Render Type', tbox, False)
##
##		self.boxes['seqlist'].content.clearSelection(blockSignals=True)
##		qbox.gui.w_status_running.setChecked(True)
##		qbox.gui.w_status_pending.setChecked(True)
##
##		tbox.listWidget.selectByValue(None, [x for x in rendertypes if x.startswith('render')],
##		                              blockSignals=True, emitSignals=False)
##
##
####		steps3 = config_tasks.get_steps3('Shot', self.config_page['projectname'], playable=True)
####		if self.config_page['project']['code'] == 'solan2':
####			steps3 = [(st.name, st.icon) for st in steps3 if st.code in ('animatic','shoot','comp')]
####		else:
####			steps3 = [(st.name, st.icon) for st in steps3]
##
####		statuses = config_tasks.get_statuses('Render', '')
####		statuses = [(st.name, st.icon) for st in statuses]
####
####		self.boxes['status'] = Box_Status(self, 'status',
####		                                  self._WIDGETNAMEX+'/box/status',
####		                                  statuses, 90)
####		self.accordions['status'] = ADD('status', 'Status', self.boxes['status'], False)
##
####		for name in ('step','status'):#, 'status'):
####			self.boxes[name].listWidget.signal_selection_changed.connect(
####			    self._emit_filters_changed)
####			self.accordions[name].clear_selection.connect(
####			    self.boxes[name].listWidget.clearSelection)


	def get_filters(self, caller='?', resolveShots=False):
		return render_scratch.get_filters(self, resolveShots=resolveShots)



class Box_RenderType(sidebar_box1.FilterBox):
	pass


class Box_Step(sidebar_box1.FilterBox):
	def get_selected(self):
		slected = self.listWidget.selectedItems()
		return  [x.text() for x in slected]

if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )