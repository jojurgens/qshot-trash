import os
from qshot.qt import QtCore, QtGui, Qt
from qshot import odict
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.toolbar3 as tb3
from qshot.loggers2 import getLogger, getLogName
import qshot.qt.widgets.lineEdit2 as lineEdit2
import qshot.qt.qtwidgets as qtw
import qshot.lib.helpers as h
from qshot.api.cache import GigaCache
_LOGNAME = getLogName(__file__)

DOUBLE_HEIGHT = True

class _Widgets(object):
	pass

class ToolBar(tb3.ToolBar):
	page_type = 'Candidate'
	__debug  = getLogger(_LOGNAME+'.ToolBar').debug
	filtersChanged = QtCore.Signal()
	"""
	def _addToolBarItems(self):
		self.widgets = self.w = _Widgets()

		self.w.textSearch = lineEdit2.FunkyLineEdit(self, delay=0.3)
		self.w.textSearch.setPlaceholderText('Search...')
		self.w.textSearch.setMinimumWidth(120)
		self.w.textSearch.setMaximumSize(QtCore.QSize(170, 16777215))
		self.w.textSearch.funkyTextDone_notTested.connect(lambda *x: self.filtersChanged.emit())
		self.mainLayout.addWidget(self.w.textSearch)

		self.filterWidgets = {'search': self.w.textSearch}

		#----------------------------------------------------------------------
		# Show hidden
		self.w.showHidden = QtGui.QCheckBox('Show Hidden')
		self.mainLayout.addWidget(self.w.showHidden)
		self.filterWidgets['show_hidden'] = self.w.showHidden
		self.w.showHidden.clicked.connect(lambda *x: self.filtersChanged.emit())

		#----------------------------------------------------------------------
		# Submitted after
		self.w.submittedCheckBox = QtGui.QCheckBox('Submitted After')
		self.mainLayout.addWidget(self.w.submittedCheckBox)

		previous_monday = h.days_in_week(offset=0)[0]
		date = self.w.submitted = QtGui.QDateEdit(self)
		date.setMinimumSize(QtCore.QSize(88, 0))
		date.setMaximumSize(QtCore.QSize(88, 16777215))
		date.setDate(QtCore.QDate(previous_monday))
		date.setCalendarPopup(True)
		date.setEnabled(False)
		self.filterWidgets['submitted'] = self.w.submitted

		self.w.submittedCheckBox.cbClicked[bool].connect(lambda x: self.w.submitted.setEnabled(x))
		self.w.submittedCheckBox.clicked.connect(lambda: self.filtersChanged.emit())
		date.dateChanged.connect(lambda *x: self.filtersChanged.emit())
		wrapWidgetInWidget(self, [self.w.submittedCheckBox, self.w.submitted], self.mainLayout)

		#----------------------------------------------------------------------
		# Chrome button
		self.w.webButton = qtw.FlatHoverButt2(self, '',
		                                     icon=qicons.apps.chrome.QIcon,
		                                     clicked=self.launchWebPage,
		                                     objectName='WebButton',
		                                        tip='Load Web Form page')
		   wrapWidgetInWidget(self, [QtGui.QLabel(''), self.w.showHidden], self.mainLayout)
		wrapWidgetInWidget(self, [QtGui.QLabel(''), self.w.webButton], self.mainLayout)

		qth.createSpacer(self.mainLayout, 1, 1, True)

	def launchWebPage(self):
		os.system(r'"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" https://www.qvistenanimation.no/wp-login.php?redirect_to=https%3A%2F%2Fwww.qvistenanimation.no%2Fwp-admin%2Fadmin.php%3Fpage%3Dgf_export%26sucuriscan_lastlogin%3D1&reauth=1')

	def getFilters(self):
		conditions = []
		searchText = self.filterWidgets['search'].text()
		if searchText:
			textFilters = []
			for col in ['main_text',
				        'name',
				        'email',
				        'job_ad',
				        'additional_info',
				        'nationality',
				        'city',
				        'position',
				        'strengths']:
				textFilters.append([col, 'contains', searchText])
			conditions.append({'operator': 'or', 'conditions': textFilters})

		for name, widget in self.filterWidgets.items():
			if name not in ('search', 'show_hidden', 'submitted'):
				checked = [x.code for x in widget.getCheckedData()]
				if checked:
					conditions.append([name,'is',checked])

		if self.w.submittedCheckBox.isChecked():
			submitted = self.w.submitted.date().toPyDate()
			conditions.append(['submitted', 'larger_or_equal', submitted])
		if not self.w.showHidden.isChecked():
			conditions.append(['hidden','is',False])

		if conditions:
			# need to wrap in an extra condition dict because the first level gets
			# stripped away at some point (reader2.GET_FUCKSHIT passing filters as
			# **filters)
			conditions =  {'conditions': {'operator': 'all', 'conditions': conditions}}
			#print '#ed23-3 conditions', conditions
			#import pprint
			#pprint.pprint(conditions)
			return conditions
		else:
			return None
"""