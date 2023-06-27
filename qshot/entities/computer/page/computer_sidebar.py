import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
from qshot import loggers
import qshot.lib.helpers as h
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
import qshot.icons2 as qicons
import qshot.api.db as db
from qshot.api.cache import GigaCache
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
#import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.entities.task.page.task_sidebar_box as task_sidebar_box
import qshot.config.tasks as config_tasks


class SideBar(sidebar.SideBar):
	page_type = 'Version'

	def _boxConfig2018(self):
		bx18 = qshot.odict()

		for colname, fit, boxType in [
		    ('category',      True, 'list'),
			#(c.sb_tags,      None,  self._tagBox),
		    ('qshot',         True,   'list'),
		    ('username',      150,   'list'),
		    ('last_login',      150,   'list'),
		    #('qshot_3',       122,   'list'),
		    #('qshot_maya',    122,   'list'),
		    #('python_deploy', True,   'list')
			]:
			if callable(boxType):
				bx18[colname] = boxType()
			else:
				#title = 'Tags' if colname=='tagstr' else colname.capitalize()
				data = GigaCache.get_columnvalues('Computer', colname)
				#combo = self.buildFilterCombo("  %s: " % title, data)
				#combo.checkStateChanged.connect(lambda *x: self.filtersChanged.emit())
				#combo.finishedEditing.connect(lambda *x: self.filtersChanged.emit())
				#self.filterWidgets[colname] = combo
				#setattr(self.w, colname, combo)
				boxClass = sidebar_box2.ListFilterBox if boxType=='list' else sidebar_box2.TagFilterBox
				bx18[colname] = {
					'boxCode': colname,
					'boxClass': boxClass,
					'boxTitle': colname.capitalize(),
					'values': data,
					'height': fit if isinstance(fit, int) else None,
					'setHeightFromItemCount': fit if isinstance(fit, bool) else False,
					'boxSuper': 'ListFilterBox',
					'objectName': 'candidate/%s' % colname
				}
		return bx18

	def _tagBox(self):
		return {
		    'boxClass': sidebar_box2.TagFilterBox,
		    'values': GigaCache.get_columnvalues('Computer', 'tagstr'),
		    'height': 200,
		    'boxTitle': 'Qube Groups',
		    'boxSuper': 'ListFilterBox'
		}

	##ef buildSidebar(self, parent, objectName2018): # SideBar
	##	super(SideBar, self).buildSidebar(parent, objectName2018)
	##	self.qubeOnlyButton = qtw.PushButton(self.gui,
	##										 'Show Qube Workers only',
	##										 checkable=True,
	##										 styleSheet=("""
	##										    QPushButton {
	##										        padding: 7px;
	##										        font-weight: bold;
	##												color: white;
	##										        background: rgb(100,100,100);
	##										        border: solid 1px #20538D;
	##										        border-radius: 4px;
	##											}
	##										    QPushButton::hover {background: rgb(140,140,140)}
	##										    QPushButton::checked {background: orange;}"""),
	##										 clicked=self.gui.sidebar_filters_changed,
	##										 icon=qicons.apps.qube.QIcon)
	##	self.gui.mainLayout.insertWidget(1, self.qubeOnlyButton)

	##def getSidebarFilters(self, caller=''): # overridden by task_sidebar
	##	filters = super(SideBar, self).getSidebarFilters(caller)
	##	##if self.qubeOnlyButton.isChecked():
	##	##	if filters:
	##	##		filters['conditions']['conditions'][0]['conditions'].append(['tagstr', 'is_not', ''])
	##	##	else:
	##	filters = {'conditions': {
	##        'conditions': [
	##            {'_hello': u'PuterPage/SideBar/3w93w973ew9y3ewdy',
	##             'conditions': [['tagstr', 'is_not', '']],
	##             'operator': 'all'}]}}
	##	return filters


if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409, 'technique':'3d'},
	                        'name':'solan2',
	                        'page_type':'Version'},
	              )
