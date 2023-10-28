_all__ = ['ComboFilterBox']

import datetime as dt
import time
if __name__=='__main__':
	from qshot.qt import QtGui
	app = QtGui.QApplication([])

import qshot.config.dbconfig as dconf
import qshot.gui.tooltips
from qshot import odict
from qshot import loggers
import qshot.core._timing
import qshot.qt.QtGui as q
import qshot.qt.qthelpers as qth
import qshot.entities.shot.form.config.old as shotform_config_old
from qshot import constants as c
from qshot.qt import QtCore
import qshot.config.projects as config_projects
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
if qshot.DEBUGMODE:
	import qshot.gui.sidebar.sidebar_seqlist2 as sidebar_seqlist
else:
	import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox
import qshot.gui.sidebar.sidebar_filters as sbf


class SideBar(sidebar.SideBar):
	page_type = 'Shot'
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar')

	def _boxConfig2018(self):
		self._log.nag('')
		from qshot.entities.sequence.page.sequence_sidebox_shotdata import Box_ShotData # avoid circular
		pageConf = self.config_page
		pageConf['stopMotion'] = pageConf['project']['technique'] == 'Stop Motion'

		bx18 = odict()

		bx18['sm_misc'] = {
			'boxClass': Box_ShotData,
			'boxTitle': 'Assets'}

		#bx18['version_date']= {
		#    'boxClass': sidebar_datebox.ShotVersionDateBox,
		#    'boxTitle': 'Version Date'}

		bx18[c.sb_tasks] = {'boxClass': sidebar_box2.TaskFilterBox,
		                    'entity_type': self.page_type,
		                    'projectname': self.projectname,
		                    'objectName': self._WIDGETNAMEX+'/TaskBox',
		                    'boxSuper': 'sidebar.Box',
		                    'boxTitle': 'Shot Tasks'}

		self.setBoxDefaults(bx18)
		return bx18

	def getSidebarFilters(self, caller=''): # overridden by task_sidebar
		msg = '%s-SideBar.get_filters() - called from %s' \
		    % (self.config_page['page_type'], caller)
		self._log.debug(msg)
		filters = sbf.getSidebarFilters(self, caller)

		# Some very hard hacking here. Get the SHOTS that match these various
		# conditions. Then return their parent seqs as the final filter
		if filters:
			from qshot import api
			shots = api.find('Shot', filters)
			if shots:
				return {
					'conditions': [['id', 'is', sorted(set([s['sequence_id'] for s in shots]))]],
					'operator': 'all'}
			else:
				return self.defaultCondition()
		else:
			return self.defaultCondition()

	def defaultCondition(self):
		return {
			'conditions': [['project_id', 'is', self.config_page.project['id']]],
					'operator': 'all'}