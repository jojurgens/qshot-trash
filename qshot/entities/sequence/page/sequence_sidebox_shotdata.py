from qshot import loggers
from qshot.entities.shot.page import shot_sidebox_shotdata
LOG = loggers.getLogger(__name__)


class Box_ShotData(shot_sidebox_shotdata.Box_ShotData):
	_log = loggers.getLogger('qshot.gui.SIDEBAR.Box_ShotData')

	def buildBox(self):
		self._log.nag('')
		super(Box_ShotData, self).buildBox()
		self.TAGS_2016.hide() # lazy donkey hack
