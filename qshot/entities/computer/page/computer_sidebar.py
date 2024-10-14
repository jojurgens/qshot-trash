import qshot
import qshot.constants as c
from qshot.api.cache import GigaCache
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
from qshot.gui.sidebar import sidebar_boxes


class SideBar(sidebar.SideBar):
	page_type = 'Version'

	def _boxConfig2018(self):
		bx18 = qshot.odict()

		for colname, fit, boxType in [
		    ('category',          True, 'list'),
		    ('username',          150,   'list'),
		    ('last_login',        150,   'list'),
			(c.sb_tags,          None,  self._tagBox),
		    ('qshot',             True,   'list'),
		    ('qshot_last_launch',  80,   'list'),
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
				boxClass = sidebar_boxes.ListFilterBox if boxType=='list' else sidebar_boxes.TagFilterBox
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
		    'boxClass': sidebar_boxes.TagFilterBox,
		    'values': GigaCache.get_columnvalues('Computer', 'tagstr'),
		    'height': 200,
		    'boxTitle': 'Tags',
		    'boxSuper': 'ListFilterBox'
		}


if __name__ == '__main__':
	sidebar._demo(
		SideBar, {
			'projectname': 'solan2',
			'project': {'code':'solan2','id':409, 'technique':'3d'},
			'name':'solan2',
			'page_type':'Version'
		},
	)
