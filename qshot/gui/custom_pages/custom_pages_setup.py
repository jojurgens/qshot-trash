__all__ = ['CustomPagesMenu', 'QProjectPagesMenu', 'buildPage']
import os
import imp
import qshot
from qshot.qt import QtGui
import qshot.qt.style as qtstyle
import qshot.config
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
from qshot.qsix import basestring
import qshot.apps.qclock.config
CUSTOM_PAGE_DIR = os.path.dirname(__file__)


class CustomPagesMenu(QtGui.QMenu):
	# TODO: Auto discovery of page modules in this folder, and maybe in some plugin folders
	def __init__(self, parent, header):
		super(CustomPagesMenu, self).__init__(parent)

		self._header = header
		#if 'dev' in __file__.lower():
		#	qth.makeAction(self, 'QClock',
		#				   lambda: self._setPageHack('QClock', None))

		qth.makeAction(self, 'Custom Columns',
	                   lambda: self._setPageHack('ColumnSchema', None))

		qth.makeAction(self, 'Qvisten Assets',
				       lambda: self._setPageHack('Asset',
										qshot.config.default_projects['qvisten_assets']))

		qth.makeAction(self, 'All Versions (beta)',
				       lambda: self._setPageHack('Version',
										qshot.config.default_projects['all_versions']))


		qth.makeAction(self, 'Computers',
	                   lambda: self._setPageHack('Computer', None))
		self.addSeparator()

		#qth.makeAction(self, 'KMB Light Setup/HDRI',
	    #               lambda: self._setPageHack('SmLightSetup', None))

		if qshot._QPROJECT:
			qth.makeAction(self, 'Roles (beta)',
						   lambda: self._setPageHack('Role', None))


		if qshot.USERNAME in qshot.config._GDPR:
			qth.makeAction(self, '    QClock TimeLogs',
			               lambda: self._setPageHack('TaskWork', None),
			               qicons.launcher.clock.QIcon)
			qth.makeAction(self, '    QClock Activities',
			               lambda: self._setPageHack('TaskGroup', None),
			               qicons.launcher.clock.QIcon)
			qth.makeAction(self, '    Nfi Accounts',
			               lambda: self._setPageHack('TaskGroupDefault', None),
			               qicons.launcher.clock.QIcon)

		if qshot.apps.qclock.config.QCLOCK_DEV:
			self.addSeparator()
			qth.makeAction(self, '    Services',
			               lambda: self._setPageHack('Service', None),
			               qicons._stupidIcon().QIcon)
			qth.makeAction(self, '    User Services',
			               lambda: self._setPageHack('UserService', None),
			               qicons._stupidIcon().QIcon)
			qth.makeAction(self, '    Project Services',
			               lambda: self._setPageHack('ProjectService', None),
			               qicons._stupidIcon().QIcon)


			self.addSeparator()
			##qth.makeAction(self, '    Qore Timelogs (deprecated)',
			##               lambda: self._setPageHack('Work', None),
			##               qicons.logos.filemaker.QIcon)
            ##
			#qth.makeAction(self, '    Qore TimeSheet (deprecated)',
			#               lambda: self._setPageHack('Qa_hours', None),
			#               qicons.icons.calendar.QIcon)
            #
			#qth.makeAction(self, '    Qore Activities (deprecated)',
			#               lambda: self._setPageHack('Qa_activities', None),
			#               qicons.logos.filemaker.QIcon)
            #
			#self.addSeparator()


		qth.makeAction(self, '    ShittyFun',
					   lambda: self._setPageHack('Skattefunn', None),
					   qicons.icons.heart.QIcon)
		qth.makeAction(self, '    Git Log',
			lambda: self._setPageHack('GitLog', None),
			ima.icon2('github'))
		self.addSeparator()

		if qshot.USERNAME in qshot.config._GDPR:
			qth.makeAction(self, 'Job Applications',
						   lambda: self._setPageHack('Candidate', None))

		##qth.makeAction(self, 'Api Documentation',
		##		       lambda: self._setPageHack('api_docs', False, newStyleCustomPage2017=True))

		qth.makeAction(self, 'Help',
				       lambda: self._setPageHack('Help', None))

		self.setStyleSheet(qtstyle.STYLESHEET.headerStyle('headerMenu'))

	def _setPageHack(self, pageType, project, newStyleCustomPage2017=False):
		from  qshot.gui import main_pages
		if pageType not in main_pages.PageManager.pages['standalone_pages'] \
		   and project and project['code'] not in ('qvisten_assets', 'all_versions'):
			qshot.RAISE_HELL('Not a standalone page')
			return

		# Yeah, I know. Use signals for this
		self._header._parent.setPage(pageType, project,
		                             newStyleCustomPage2017=newStyleCustomPage2017, caller='PagesMenu')
		self._header.pageLink_Pages.setChecked(True)



class QProjectPagesMenu(CustomPagesMenu):
	# TODO: Auto discovery of page modules in this folder, and maybe in some plugin folders
	def __init__(self, parent, header):
		QtGui.QMenu.__init__(self, parent)
		self._header = header

		qth.makeAction(self, 'Departments',
	                   lambda: self._setPageHack('Department', None))

		qth.makeAction(self, 'TaskGroup Defaults',
	                   lambda: self._setPageHack('TaskGroupDefault', None))

		self.setStyleSheet(qtstyle.STYLESHEET.headerStyle('headerMenu'))

	def _setPageHack(self, pageType, project, newStyleCustomPage2017=False):
		from  qshot.gui import main_pages
		if pageType not in main_pages.PageManager.pages['standalone_pages'] \
		   and project and project['code'] not in ('qvisten_assets', 'all_versions'):
			qshot.RAISE_HELL('Not a standalone page')
			return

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