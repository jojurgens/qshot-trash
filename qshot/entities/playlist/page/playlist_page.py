import qshot
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.playback as playback
import qshot.entities.playlist.page.playlist_menu as playlist_menu

from qshot.qt import QtGui, QtCore, Qt, QtWebKit
import qshot.icons2 as qicons
import qshot.gui.pages.entity_page as entity_page

from qshot import loggers


class CustomTabTest(QtGui.QWidget):
	_widget_namex = 'CustomTabTest'
	def __init__(self, parent, APPX, **swallow):
		super(CustomTabTest, self).__init__(parent)
		self.appx = APPX
		self._built = False

	def showEvent(self, event):
		if not self._built:
			lay = QtGui.QVBoxLayout(self)
			self.setLayout(lay)
			##from qshot.qt.widgets._testing.imagelabel import ArtLabel
			##self.content = ArtLabel(self)
			##self.content.load(r"C:\qvisten_pipeline\qshot\icons\BigBuckBunny_640.png")
			self.content = QtGui.QPushButton('Button')
			lay.addWidget(self.content)
			self._built = True
		super(CustomTabTest, self).showEvent(event)


class Page(entity_page.EntityPage, playback.PlaybackMixin):
	__log = loggers.getLogger(__name__+'.Page')
	page_type = qshot.constants.PLAYLIST_PAGETYPE

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': qshot.gui.menus.ViewContextMenu,
	        'GridContextMenuX_module': qshot.gui.menus
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'gridConfig (page) hello': 398392,
	        'acceptDropXXX': True
	    },

	    'pageConfig2017': {
	        'sidebar_width': 300,
	        'has_sidebar': True,
	        'has_right_sidebar': True,
	        'auto_load': False,
	        'side_tabs': [('CustomTabTest', {'class': CustomTabTest,
	                                         'code': 'CustomTabTest',
	                                         'name': 'CustomTabTest',
	                                         'icon': qicons.actions.edit_document.QIcon,
	                                         'args': {}})]
	    }
	}
	#_refactor_page_constructor = True

	def _buildRightPane(self):
		super(Page, self)._buildRightPane()
		webWidget = QtWebKit.QWebView(self.widget)
		webWidget.setObjectName('assetWebView')
		self.rightPane.tabWidget.addTab(webWidget,
		                                qicons.icons.publish.getQIcon(),
		                                'Info')
		return self.sidePanel


	def receivedDrop(self, view, rowData, dropped):
		isinstance(self, entity_page.EntityPage)
		from qshot.sql.model import PlayItem, Playlist, Shot, Version
		box = self.sidebar.sideBarWidget.boxes['sbrev_playlists']
		slectedPlaylist = box.content.selectedEntities()[0]

		playlist = Playlist.find_one(Playlist.id==slectedPlaylist['id'])
		items = []
		for drop in dropped['droppedEntities']:
			if drop['entity_type']=='Shot':
				shot = Shot.find_one(Shot.id==drop['id'])
				version = Version.find_one(Version.id==drop['Version>id'])
			else:
				version = Version.find_one(Version.id==drop['id'])
				shot = Shot.find_one(Shot.id==version.shot_id)

			item = PlayItem(project=playlist.project,
							playlist = playlist,
							sequence = shot.sequence,
							code = version.code,
							version_id = version['id'],
							version    = version,
							link_type  = 'Version',
							_thumbnail = version._thumbnail,
							#cut_order  = (i+1)*100,
							cut_in     = shot.cut_in,
							cut_out    = shot.cut_out,
							edit_in    = shot.edit_in,
							edit_out   = shot.edit_out,
							source_in  = version.source_in,
							source_out = version.source_out,
							audio      = shot.audio,
							audio_offset = shot.audio_offset,
							cut_duration = shot.cut_duration,
							)
			item.add_to_session()
		item.commit()
		self.reloadGridFromPage()


	def __EntityPage_mainWidget_on_received_drop(self, view, cell, dropped): # anchor
		"""Handle dropped thumbnail"""
		isinstance(self, entity_page.EntityPage)
		if self.page_type == 'Version'\
		   and hasattr(self, 'SUBTAB_PARENT_ENTITIES_HACK'):
			import qshot.entities.version.scan_folders4 as scan
			for thing in scan._VERSION_DROP_HACK_(self.SUBTAB_PARENT_ENTITIES_HACK[0],
			                                      dropped):
				self.pageGrid.reload('Version receivedDrop')
			return