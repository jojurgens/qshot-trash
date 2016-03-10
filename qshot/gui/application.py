import os, sys
import _qshot_core
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.commands as qshot_commands

class Application(_qshot_core.Application):
	__id__ = ('qScripts','qShot_%s%s' \
	           % (qshot.__version__, ('', '_maya')['maya' in sys.executable]))
	name = 'QshotWindow'
	THINGS = {}
	PAGES = {}
	SUBPAGES = {}

	_beta = {
	    'use_view_under_mouse': False
	}

	def __init__(self, projectname='', parent_widget=None):
		self.app_id = self.__id__
		self.id = self.__id__
		super(Application, self).__init__(projectname=projectname,
		                          parent_widget=parent_widget)