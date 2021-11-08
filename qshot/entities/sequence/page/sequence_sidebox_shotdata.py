from __future__ import print_function

import qshot
from qshot import api
import qshot.qt.qthelpers as qth
from  qshot.qt import QtGui, QtCore, Qt
import qshot.qt.QtGui as q
import qshot.lib.debug
import qshot.api.query_custom as query_custom
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
from qshot.qt.widgets import lineEdit2 as lineEdit
from qshot.qt.widgets.separator import Separator
import qshot.entities.shot.form.config.old as shotform_config_old
import qshot.entities.shot.form.config as shotform_config

from qshot.entities.shot.page import shot_sidebox_shotdata


from qshot import loggers
LOG = loggers.getLogger(__name__)


class Box_ShotData(shot_sidebox_shotdata.Box_ShotData):
	_log = loggers.getLogger('qshot.SIDEBAR.Box_ShotData')

	def buildBox(self):
		self._log.nag('')
		super(Box_ShotData, self).buildBox()
		self.TAGS_2016.hide() # lazy donkey hack
		# Text search combo
##		if not (self.config_page['project']['code'] == 'sabeltann'
##		        and self.config_page['page_type']=='Shot'):
##			self._buildTextSearchWidget()
			#self.mainLayout.addWidget(Separator(self))

##		# Tags
##		project_id = self.parent().config_page.project['id']
##		self._buildTagsRow()
##		self.mainLayout.insertWidget(0, self.TAGS_2016)