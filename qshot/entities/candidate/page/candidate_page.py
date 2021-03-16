from __future__ import print_function
import time
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.gui.pages.entity_page as entity_page
import qshot.sql.helpers as sqh
import qshot.loggers2 as loggers
from qshot.qgrid2.columns import Column
import qshot.entities.candidate.page.candidate_menu as menu
import qshot.entities.candidate.form.candidate_form as form

from qshot.loggers2 import getLogger, getLogName
_LOGNAME = getLogName(__file__)
_debug = getLogger(_LOGNAME).debug

class TestPanel(QtGui.QWidget):

	def __init__(self, parent, *args, **kwargs):
		super(TestPanel, self).__init__(parent)

	def showEvent(self, event):
		if not getattr(self, '_built', False):
			lay = QtGui.QVBoxLayout(self)
			self.setLayout(lay)
			from qshot.qt import QtWebKit
			self.content =  QtWebKit.QWebView(self)
			self.content.setStyleSheet('')
			palette = self.content.palette()
			palette.setBrush(QtGui.QPalette.Base, QtGui.QBrush(QtGui.QColor('white')))
			self.content.setPalette(palette)
			self.content.setUrl(QtCore.QUrl('https://www.boring3d.com/daily_archive.htm')) # PySide2 fail
			lay.addWidget(self.content)
			self._built = True
		super(TestPanel, self).showEvent(event)

	def loadPanel(self, *args, **kwargs):
		import requests
		r = requests.get('http://www.randomtext.me/api/')
		print(r.json()['text_out'])

	def clear(self):
		pass


class Page(entity_page.EntityPage):
	page_type = 'Candidate'
	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': menu.ViewContextMenu,
	        'GridContextMenuX_module': menu
	    },
	    'pageConfig2017': {
	        'has_right_sidebar': True,
	        'has_sidebar': True,
	        'side_tabs': [
	            ('Form', {'class': form.Form,
	                      'trf_pageType': 'Booooooo',
	                      'trf_hello': '3disw',
	                      'code': 'candidate',
	                      'name': 'Candidate',
	                      'icon': 'shotgun.User'}),
	            ('TestPanel', {'class': TestPanel,
	                           'code': 't*fishfuck',
	                           'name': 'Oh YEAH!',
	                           'icon': 'qicons.actions.edit_document',
	                           'tip': 'Hello, there',
	                           'args': {}})]
	    },
	    'gridConfig2017': {
	        'defaultGrouping': 'location'
	    }
	}
##	def __init__(self, *args, **kwargs):
##		super(Page, self).__init__(*args,**kwargs)


	def buildPage(self, subtabNameHack=None):
		if qshot.DEV:
			# Skip the password
			return super(Page, self).buildPage()

		# Show password dialog
		self.DIALOG_HACK = ''
		while 1:
			dlg = PwDialog(self.widget)
			result = dlg.exec_()
			if self.widget.DIALOG_HACK=='ok':
				return super(Page, self).buildPage()
			elif self.widget.DIALOG_HACK=='wrong':
				pass
			else:
				return
##				self.mainLayout = QtGui.QHBoxLayout(self.widget)
##				butt = QtGui.QLabel('shit ass')
##				icon = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\icons\no_trespassing.jpg")
##				butt.setPixmap(icon)
##				self.mainLayout.addWidget(butt)
##				self.PW_FAIL = True
##				return False

	def _init_slots_after_build(self):
		# todo: mega clean where filters from ToolBar, Left and Right panels are set up
		# yeah man, only do here?
		super(Page, self)._init_slots_after_build()
		self.toolBar.filtersChanged.connect(self.load)

	def load(self, filters=None, clear=True, force=False, inject=None,
	         maintain_selection=True, caller='EntityPage', **kwargs):
		qshot.RAISE_HELL('candidate.Page.load')
		if getattr(self, 'PW_FAIL', False):
			return
		args = locals().copy(); del(args['self'])
		args['filters'] = self.toolBar.getFilters()
		entity_page.EntityPage.loadManager.gigaLoad(self, **args)


	def get_filters(self, caller='?'):
		qshot.RAISE_HELL('candidate.Page.get_filters')
		filters = {
		    'search_text': "self.toolBar.fil.text()",
##		    ##'active': self.toolBar.flt_active_only.isChecked(),
##		    ##'assign_tasks': self.toolBar.flt_assign_tasks.isChecked(),
##		    ##'long_gone': self.toolBar.flt_long_gone.isChecked()
		}
		return filters

	def _on_grid_selection_changed_DATA(self, view, rows):
		self.form.load(view.columns(),
		               [x['sourcedata'] for x in rows])

	def _on_selection_changed(self, rows):
		if self.sub_tabs:
			self.sub_tabs.loadVisibleTabs([r.sourcedata for r in rows]) # same as super

	def subTabBuilt2018(self, tabLayout, tabName, tabLabel, lazyWidget, tabWidget):
		super(Page, self).subTabBuilt2018(tabLayout, tabName, tabLabel, lazyWidget, tabWidget)
		if hasattr(tabWidget, 'widget') and hasattr(tabWidget.widget, 'formSaved'):
			tabWidget.widget.formSaved.connect(lambda x: self.pageGrid._on_data_edited(**x))




class PwDialog(QtGui.QDialog):
	ok = QtCore.Signal()
	wrong = QtCore.Signal()
	def __init__(self, parent):
		super(PwDialog, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)
		self.setLayout(lay)

		self.label = QtGui.QLabel('Enter the pa'+'ssword, yo')
		self.text = QtGui.QLineEdit(self)
		lay.addWidget(self.label)
		lay.addWidget(self.text)

		self.buttonBox = QtGui.QDialogButtonBox(self)
		#self.buttonBox.setOrientation(Qt.Vertical)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Ok |  QtGui.QDialogButtonBox.Cancel)
		self.buttonBox.accepted.connect(self.accept)
		self.buttonBox.rejected.connect(self.reject)
		lay.addWidget(self.buttonBox)

	def accept(self):
		pw = self.text.text()
		if pw=='leif':
			self.parent().DIALOG_HACK = 'ok'
			super(PwDialog, self).accept()
		else:
			self.parent().DIALOG_HACK = 'wrong'
			super(PwDialog, self).reject()

	def reject(self):
		self.parent().DIALOG_HACK = 'cancel'
		super(PwDialog, self).reject()

if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.candidate(
	    has_sidebar = True,
	    has_movie = False,
	    auto_load = False,
	    has_subtabs = False
	)

