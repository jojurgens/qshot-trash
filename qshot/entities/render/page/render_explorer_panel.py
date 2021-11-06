import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.widgets.stateful
import qshot.gui.explorer.explorer_widget as explorer_widget
import qshot.entities.render.render_reader as render_reader
from qshot import loggers as loggers
import qshot.gui.pages.tabs as tabs


class RenderExplorerPanel(tabs.PagePanel):
	_widget_namex = 'RenderExplorer'
	_log = loggers.getLogger(__name__+'.RenderExplorerPanel')

##	def __init__(self, parent, SUBTAB_ARGS, **se):
##		self._log.debug('')
##		self._WIDGETNAMEX = SUBTAB_ARGS['name']+'/RenderExplorer'
##		super(RenderExplorerPanel, self).__init__(parent)
##
##		layout = QtGui.QVBoxLayout(self)
##		layout.setMargin(0)
##		self.setLayout(layout)
##
##		self.content = RenderExplorerWidget(self, SUBTAB_ARGS=SUBTAB_ARGS,
##		                                    objectName = self._WIDGETNAMEX+'/RenderExplorerWidget')
##		layout.addWidget(self.content)

	def buildPanel(self):
		# Same as default method, except we have a different browser widget
		self._qtw = {}

		self.mainLayout = QtGui.QVBoxLayout(self)
		self.mainLayout.setMargin(0)
		self.setLayout(self.mainLayout)

		self.content = RenderExplorerWidget(self, self.app18,
											SUBTAB_ARGS=self.trf_parentPageConfig,
											objectName=self.objectName()+'/RenderExplorerWidget')
		self.content.signal_subtab_to_parent_2019.connect(
		    lambda *x: self.signal_subtab_to_parent_2019.emit(*x))
		self.content.explorerOpen.connect(
			lambda files: self.signal_subtab_to_parent_2019.emit('explorerOpen', {'files': files}))

		self.mainLayout.addWidget(self.content)

	def loadPanel(self, parentPageData, **swallow):
		#what = [self.toolbar.buttons[k] for k in ('sourcefile','ass','output') if self.toolbar.buttons[k].isChecked()]
		self.content.set_shitfucker('', '', parentPageData)

	def clear(self):
		self.content.hide_widgets()


class RenderExplorerWidget(explorer_widget.ExplorerWidget):
	_log = loggers.getLogger(__name__+'.RenderExplorerWidget')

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


