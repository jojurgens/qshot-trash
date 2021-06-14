__all__ = ['CustomPagesMenu','buildPage']
import os
import imp
import qshot
from qshot.qt import QtGui
import qshot.config as CONFIG
import qshot.qt.qthelpers as qth
CUSTOM_PAGE_DIR = os.path.dirname(__file__)


class CustomPagesMenu(QtGui.QMenu):
	# TODO: Auto discovery of page modules in this folder, and maybe in some plugin folders
	def __init__(self, parent, header):
		super(CustomPagesMenu, self).__init__(parent)
		self.isAdmin = qshot.LoggedInUser.user.code \
			in [u'fredrik_arntzen', u'Raymond_kreppene',
				u'Sylvia_Clausen', u'arnfinn_moseng', u'Jo_Jurgens']

		self._header = header

		if self.isAdmin:
			qth.makeAction(self, 'TimeLogs',
				lambda: self._setPageHack('TaskWork', None))
			qth.makeAction(self, 'Activities',
				lambda: self._setPageHack('Work', None))
			qth.makeAction(self, 'Filemaker Hours',
				lambda: self._setPageHack('Qa_hours', None))
			qth.makeAction(self, 'Filemaker Activities',
				lambda: self._setPageHack('Qa_activities', None))
		self.addSeparator()

		qth.makeAction(self, 'KMB Unit Setup',
	                   lambda: self._setPageHack('SmUnitSetup', None))

		qth.makeAction(self, 'KMB Light Setup/HDRI',
	                   lambda: self._setPageHack('SmLightSetup', None))

		qth.makeAction(self, 'Job Applications',
	                   lambda: self._setPageHack('Candidate', None))

		qth.makeAction(self, 'Custom Columns',
	                   lambda: self._setPageHack('ColumnSchema', None))

		qth.makeAction(self, 'Computers',
	                   lambda: self._setPageHack('Computer', None))
		self.addSeparator()

		qth.makeAction(self, 'Qvisten Assets',
				       lambda: self._setPageHack('Asset',
				                            CONFIG.default_projects['qvisten_assets']))
##		self.addSeparator()
##		qth.makeAction(self, 'Maya Rigs',
##				       lambda: self._setPageHack('Asset',
##				                            CONFIG.default_projects['mayarigs']))
##		qth.makeAction(self, 'Blender Assets',
##				       lambda: self._setPageHack('Asset',
##				                            CONFIG.default_projects['assetlib_demo']))


		##qth.makeAction(self, 'Api Documentation',
		##		       lambda: self._setPageHack('api_docs', False, newStyleCustomPage2017=True))

		qth.makeAction(self, 'Help',
				       lambda: self._setPageHack('Help', None))

		self.setStyleSheet(CONFIG.look['stylesheets']['header_menu'])

	def _setPageHack(self, pageType, project, newStyleCustomPage2017=False):
		from  qshot.gui import main_pages
		if pageType not in main_pages.PageManager.pages['standalone_pages']:
			qshot.RAISE_HELL('Not a standalone page')
		# Yeah, I know. Use signals for this
		self._header._parent.setPage(pageType, project,
		                             newStyleCustomPage2017=newStyleCustomPage2017, caller='PagesMenu')
		self._header.pageLink_Pages.setChecked(True)


_MODULES = {}


def buildPage(parent, app, pageName, project, **kwargs):
	if isinstance(project, basestring):
		projectname = project
	elif project:
		projectname = project['code']
	else:
		projectname = ''
	pageId = (projectname, pageName)
	if pageId in _MODULES:
		# Return previously imported module
		module = _MODULES[pageId]
	else:
		module = imp.load_module(pageName,
		                         *imp.find_module(pageName, [CUSTOM_PAGE_DIR]))
		_MODULES[pageId] = module

	page = module.main(parent, app, project)
	return page