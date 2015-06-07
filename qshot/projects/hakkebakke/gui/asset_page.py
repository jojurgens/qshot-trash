from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.entities.asset.page.asset_page as asset_page
import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)+'-hakkebakke'

class Page(asset_page.Page):
	__log = _loggers.register_logger(_LOGNAME+'.Page')

	def _buildSidePanel(self):
		super(Page, self)._buildSidePanel()
		butt = QtGui.QPushButton('BUTT')
		self.sidePanel.tabWidget.addTab(butt,
		                                qicons.filetypes.mov.getQIcon(),
		                                'HAKKE CUSTOM TAB')
		return self.sidePanel