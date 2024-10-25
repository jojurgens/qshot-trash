_all__ = ['ComboFilterBox']

import datetime as dt
import time
if __name__=='__main__':
	from qshot.qt import QtGui
	app = QtGui.QApplication([])

import qshot
import qshot.config.dbconfig as dconf
import qshot.gui.tooltips
from qshot import odict
from qshot import loggers
import qshot.core._timing
import qshot.qt.QtGui as q
from qshot import constants as c
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_seqlist2 as sidebar_seqlist
import qshot.gui.sidebar.datefilterbox.old_datebox as sidebar_datebox
from qshot.gui.sidebar import sidebar_boxes


class SideBar(sidebar.SideBar):
	page_type = 'Shot'
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar')

	def __init__(self, *args, **kwargs):
		tm = time.time()
		self._log.nag('shot_sidebar.SideBar.__init__')
		super(SideBar, self).__init__(*args, **kwargs)
		tm, msg = qshot.core._timing._timing_message('build_sidebar', self.objectName(),
		                                        'Sidebar DONE', tm)
		self._log.info(msg)

	def _boxConfig2018(self):
		self._log.nag('')
		from qshot.entities.shot.page.shot_sidebox_shotdata import Box_ShotData # avoid circular
		pageConf = self.config_page
		pageConf['stopMotion'] = pageConf['project']['technique'] == 'Stop Motion'

		bx18 = odict()
		bx18['seqlist'] = {
		    'boxClass': sidebar_seqlist.Box_SeqList,
		    'boxTitle': 'Sequence'
		}
		bx18['sm_misc'] = {
			'boxClass': Box_ShotData,
			'boxTitle': 'Shot Data'
		}

		from qshot.api import cache as api_cache
		tags = api_cache.TagCacheOld.get_tags(
			self.config_page['page_type'],
			self.config_page.project['id']
		)

		bx18[c.sb_tags] = {
		    'boxClass': sidebar_boxes.TagFilterBox,
		    'values': tags,
		    'maximumHeight': 150,
		    'boxTitle': 'Tags Beta',
		    'boxSuper': 'ListFilterBox'
		}
		try:
			if dconf.show_qube_page.getbool(self.config_page['project']['id']):
				from  qshot.gui.pages import get_page_module
				module = get_page_module('qube', '', 'shot_sidebar_qube')
				import render_page.page.shot_sidebar_qube as module # type: ignore
				bx18['qube']= {
					'boxClass': module.Box_Qube, # type: ignore
					'boxTitle': 'Qube'
				}
		except:
			# Not terribly important, so just keep on truckin'
			qshot.report_exception()

		bx18['version_date']= {
		    'boxClass': sidebar_datebox.ShotVersionDateBox,
		    'boxTitle': 'Version Date'
		}

		bx18[c.sb_tasks] = {
			'boxClass': sidebar_box2.TaskFilterBox,
			'entity_type': self.page_type,
			'projectname': self.projectname,
			'objectName': self._WIDGETNAMEX+'/TaskBox',
			'boxSuper': 'sidebar.Box',
			'boxTitle': 'Tasks'
		}
		self.setBoxDefaults(bx18)
		return bx18

	def _setTaskStatusesSameAsTaskGui(self, steps_statuses,
	                                  blockSignals=False): # @2qr21
		"""
		Only used by task_status window - changes the task filter settings
		depending on what is selected in the task grid."""
		self._log.nag('')
		# Do NOT clear seqlist selection
		## self.boxes['seqlist'].clear_selection(blockSignals=True)
		self.boxes[c.sb_tasks].clearSelection(blockSignals=True)
		for step, status in steps_statuses.items():
			self.boxes[c.sb_tasks].setValues(step, None, status)
		if not blockSignals:
			self._emit_filters_changed('_change_task_status2')

if __name__ == '__main__':
	import qshot
	sidebar._demo(SideBar, qshot.sdict(**{'projectname': 'kutoppen2',
	                                      'project': {'code':'kutoppen2','id':1202,
	                                                  'technique':'3d'},
	                                      'name':'kutoppen2',
	                                      'page_type':'Shot'}))