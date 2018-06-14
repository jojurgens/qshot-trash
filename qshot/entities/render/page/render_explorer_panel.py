import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.widgets.stateful
import qshot.gui.explorer.explorer_widget as explorer_widget
import qshot.entities.render.render_reader as render_reader
from qshot import loggers
_LOGNAME = loggers.get_logname(__file__)


class RenderExplorerPanel(qshot.qt.widgets.stateful.StatefulFrame):
	_widget_namex = 'RenderExplorer'
	__debug = loggers.register_logger(_LOGNAME+'.RenderExplorerPanel').debug

	def __init__(self, parent, SUBTAB_ARGS):
		self.__debug('')
		self._WIDGETNAMEX = SUBTAB_ARGS['name']+'/RenderExplorer'
		super(RenderExplorerPanel, self).__init__(parent)

		layout = QtGui.QVBoxLayout(self)
		layout.setMargin(0)
		self.setLayout(layout)

		self.content = RenderExplorerWidget(self, SUBTAB_ARGS=SUBTAB_ARGS,
		                                    objectName = self._WIDGETNAMEX+'/RenderExplorerWidget')
		layout.addWidget(self.content)

	def load(self, data):
		#what = [self.toolbar.buttons[k] for k in ('sourcefile','ass','output') if self.toolbar.buttons[k].isChecked()]
		self.content.set_shitfucker('', '', data)

	def clear(self):
		self.content.hide_widgets()


class RenderExplorerWidget(explorer_widget.ExplorerWidget):
	__debug = loggers.register_logger(_LOGNAME+'.RenderExplorerWidget').debug

	def set_shitfucker(self, entity_type, what, data, **swallow):
		if not what:
			if self.toolbar.buttons['sourcefile'].isChecked():
				what = 'sourcefile'
			elif self.toolbar.buttons['ass'].isChecked():
				what = 'ass'
			else:
				what = 'output'
		if not data:
			data = self.APP.page().selectedEntities()

		jobinfo = render_reader.get_jobinfo(data[0]['id'])
		if what=='sourcefile':
			path = os.path.dirname(jobinfo['job']['package']['--maya_scene'])
		elif what=='ass':
			path = os.path.dirname(jobinfo['sourcepath'])
		else:
			path = os.path.dirname(jobinfo['destpath'])
		self.chdir(path)

		butts = [self.toolbar.buttons[k] for k in ('sourcefile','ass','output')]
		[butt.setVisible(True) for butt in butts]
		if not any([b.isChecked() for b in butts]):
			self.toolbar.buttons['output'].setChecked(True)
		self.toolbar.dev_checkBox.setVisible(False)
		self.toolbar.dev_checkBox.setText('')


