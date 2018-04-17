import qshot
import qshot.gui.pages.sidebar as sidebar
from qshot.entities.shot.page.shot_sidebar import *
import qshot.config_tasks as config_tasks
import qshot.entities.render.page.scratch as render_scratch
import qshot.sql.helpers as sqh

import qshot.config as CONFIG
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

# Shot
class SideBar(SideBar):
	page_type = 'Render'

	__debug = loggers.register_logger(_LOGNAME+'SideBar').debug
	__debug2 = (loggers.register_logger(_LOGNAME+'.SideBar').info \
	            if loggers.annoying_logging['SideBar'] else lambda *x: x)
	__critical = loggers.register_logger(_LOGNAME+'SideBar').critical
	__signal = loggers.register_logger(_LOGNAME+'SideBar.signals').warn


	def add_items(self, seqlist_height=120):
		self.__debug2('')
		ADD = self.accordion_widget.addItem

		self._settings = self.get_saved_settings()

		from qshot.lib.dicts import odict
		self.boxes = odict()

		self.boxes.seqlist = ('seqlist', 'Sequence')
		self._add_box('seqlist', 'Sequence')

		import qshot.entities.shot.page.shot_sidebar_qube as qubebox
		qbox = self.boxes['qube'] = qubebox.Box_Qube(self)
		self.accordions['qube'] = ADD('qube', 'Qube', qbox, False)


		rendertypes = sqh.execute(('SELECT rendertype FROM Renderjob'
		                           ' WHERE project_id=%i GROUP BY rendertype')
		                          % self.config_page['project']['id'])
		rendertypes = sorted([x['rendertype'] for x in rendertypes
		                      if x['rendertype'] not in ('', 'qshot', 'movie','rvio')])

		tbox = Box_RenderType(self, 'rendertype',
		                      self._WIDGETNAMEX+'/box/rendertype',
		                      rendertypes, setHeightFromItemCount=True)
		self.boxes['rendertype'] = tbox
		self.accordions['rendertype'] = ADD('rendertype', 'Render Type', tbox, False)

		self.boxes['seqlist'].content.clearSelection(blockSignals=True)
		qbox.gui.w_status_running.setChecked(True)
		qbox.gui.w_status_pending.setChecked(True)
		qbox.setEnabledWidgets()

		tbox.listWidget.selectByValue(None, [x for x in rendertypes if x.startswith('render')],
		                              blockSignals=True, emitSignals=False)



##		steps3 = config_tasks.get_steps3('Shot', self.config_page['projectname'], playable=True)
##		if self.config_page['project']['code'] == 'solan2':
##			steps3 = [(st.name, st.icon) for st in steps3 if st.code in ('animatic','shoot','comp')]
##		else:
##			steps3 = [(st.name, st.icon) for st in steps3]

##		statuses = config_tasks.get_statuses('Render', '')
##		statuses = [(st.name, st.icon) for st in statuses]
##
##		self.boxes['status'] = Box_Status(self, 'status',
##		                                  self._WIDGETNAMEX+'/box/status',
##		                                  statuses, 90)
##		self.accordions['status'] = ADD('status', 'Status', self.boxes['status'], False)

##		for name in ('step','status'):#, 'status'):
##			self.boxes[name].listWidget.signal_selection_changed.connect(
##			    self._emit_filters_changed)
##			self.accordions[name].clear_selection.connect(
##			    self.boxes[name].listWidget.clearSelection)


	def get_filters(self, caller='?', resolveShots=False):
		return render_scratch.get_filters(self, resolveShots=resolveShots)



class Box_RenderType(sidebar.FilterBox):
	pass


class Box_Step(sidebar.FilterBox):
	def get_selected(self):
		slected = self.listWidget.selectedItems()
		return  [x.text() for x in slected]

if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )