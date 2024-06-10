from qshot import constants as c
from qshot.lib.qpath import pathstr
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.playback
from qshot import loggers
import qshot.entities.version.page.form.version_form as form
import qshot.entities.version.page.version_menu as version_menu


class Page(entity_page.EntityPage, qshot.gui.pages.playback.PlaybackMixin):
	page_type = 'Version'

	_config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: version_menu.ViewContextMenu
	    },
	    'pageConfig2017': {
	        'sidebar_width': 300,
	        'side_tabs': [
	            ('Form', {'class': form.Form,
	                      'trf_pageType': 'Version',
	                      'trf_hello': 'f3fqf',
	                      'code': 'version',
	                      'name': 'Version Data',
	                      'icon': 'qicons.actions.edit_document'
						  })]
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'defaultGrouping': 'shotname',
	        'gridConfig (page) hello': 989711
	    }
	}
	_log = loggers.getLogger(__name__+'.Page')

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)
		self._renderPageDialog = None

	def _setPageConfig(self, *args, **kwargs):
		super(Page, self)._setPageConfig(*args, **kwargs)
		if self.projectname=='all_versions':
			self.config_page.gridConfig.defaultGrouping = 'projectname'


	def runCommand(self, name, args=None):
		# New Command thing that includes entities and stuff with args and
		# auto discovers what action to run
		if name=='allVersionsToolbar':
			dateBox = self.sidebar.boxes['dates']
			dateBox.setDateRange('today')
			self.sidebar.accordions['dates'].setCollapsed(False)
		else:
			super(Page, self).runCommand(name, args)
			
	""" # deprecate24
	def _command_delegator(self, what, args):
		if what=='showRenderDialog':
			# This shit is deprecated, but we still want to be able to use it
			# for reference purposes. Just some dirty sys.path hacking
			if not self._renderPageDialog or 1:
				from qshot.gui.pages import get_page_module
				render_page = get_page_module('Render', 'xx', 'page')

				self._renderPageDialog = \
				    render_page.VersionRendersDialog(self.widget, self.app18, self.project)
			self._renderPageDialog.show()
			self._renderPageDialog._loadRenderDialog(self.selectedEntities())
			self.widget.signal_afterGridSelectionChanged.connect(
			    lambda x: self._renderPageDialog._loadRenderDialog(self.selectedEntities()))
		else:
			super(Page, self)._command_delegator(what, args)
	"""

	def getInfoText(self, selectedRowsData):
		if not self.ENTITY_LIST2:
			return ''
		count_all = len(self.ENTITY_LIST2)
		selectedRowsData = selectedRowsData or []
		count_selected = len(selectedRowsData)
		all_frames = 0
		for v in self.ENTITY_LIST2:
			if v['length']:
				all_frames += v['length']
		slected_frames = 0
		for v in selectedRowsData:
			if v['length']:
				slected_frames += v['length']

		totalsize = 0
		if count_selected and count_all!=count_selected:
			text = '%i/%s versions (%i frames)' % (count_selected, count_all, slected_frames)
			for v in selectedRowsData:
				if v['size']:
					totalsize += v['size']

		elif self.ENTITY_LIST2:
			text = '%i version%s (%i frames)' % (count_all, ('','s')[count_all>1], all_frames)
			for v in self.ENTITY_LIST2:
				if v['size']:
					totalsize += v['size']
		else:
			text = ''

		if count_all and totalsize == 0:
			text += ' - 0 kb'
		elif totalsize:
			text += ' - '+pathstr.size_pretty('', totalsize)
		return text