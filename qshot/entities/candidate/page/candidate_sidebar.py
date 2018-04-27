import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.loggers as loggers
import qshot.lib.helpers as h
import qshot.qt.qthelpers as qth
import qshot.api.db as db
from qshot.api.cache import GigaCache
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
#import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.entities.task.page.task_sidebar_box as task_sidebar_box
import qshot.config_tasks as config_tasks


class SideBarGui(sidebar.SideBarGui):

	def _boxConfig2018(self):
		THIS = self
		DADDY = self.DADDY

		bx18 = qshot.odict()

		for colname, fit, boxType in [
		    ('category',True, 'list'),
		    ('position',250, 'list'),
		    ('interest', False, 'list'),
		    ('tagstr', False, 'tags'),
		    ('nationality', False, 'list')]:

			title = 'Tags' if colname=='tagstr' else colname.capitalize()
			data = GigaCache.get_columnvalues('Candidate', colname)
			#combo = self.buildFilterCombo("  %s: " % title, data)
			#combo.checkStateChanged.connect(lambda *x: self.filtersChanged.emit())
			#combo.finishedEditing.connect(lambda *x: self.filtersChanged.emit())
			#self.filterWidgets[colname] = combo
			#setattr(self.w, colname, combo)
			boxClass = sidebar_box2.ListFilterBox if boxType=='list' else sidebar_box2.TagFilterBox
			bx18[colname] = {
			    'boxCode': colname,
			    'boxClass': boxClass,
			    'boxTitle': title,
			    'values': data,
			    'height': fit if isinstance(fit, int) else None,
			    'setHeightFromItemCount': fit if isinstance(fit, bool) else False,
			    'boxSuper': 'ListFilterBox',
			    'objectName': 'candidate/%s' % colname
			}
		return bx18


class SideBar(sidebar.SideBar):
	page_type = 'Version'
	_guiClass = SideBarGui

if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409, 'technique':'3d'},
	                        'name':'solan2',
	                        'page_type':'Version'},
	              )
