from qshot.qt import QtGui
import qshot.entities.shot.page.shot_toolbar as shot_toolbar
import qshot.icons2 as qicons

class ToolBar(shot_toolbar.ToolBar):
	def add_step_combo(self, owner, layout):
		# Setung step for playback doesn't work on seq page
		pass

	def set_step(self, step, blockSignals):
		pass