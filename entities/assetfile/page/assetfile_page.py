import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.pages.entity_page
import qshot.entities.assetfile.page.assetfile_menu as assetfile_menu
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

import qshot.gui.menus
class GridContextMenu(qshot.gui.menus.ViewContextMenu):
	def add_items(self):
		reload(assetfile_menu)
		assetfile_menu.add_items(self)


	# make view emit its doubleClick signal, in order to run whichever command
	# that action is mapped to.
	# This should be moved to qgrid.menus.BaseMenu, but fix that later
	sig_emitDoubleClicked = QtCore.pyqtSignal(object)


	def _emit_doubleClicked(self):
		#self.__debug('')
		index = self.parent().getSelectedIndexes()[0]
		self.sig_emitDoubleClicked.emit(index)


class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Assetfile'

	_config_page_specific = {
	    'auto_load': False,
	    'has_sidebar': False,
	    'has_details': False,
	    'has_subtabs': False,
	    'thumbnailRatio': 1,
	    'classes': {
	        'contextMenu': GridContextMenu # dont need this, use get_module
	    }

	}
	__debug = register_logger(_LOGNAME+'.Page').debug
	__signal = register_logger(_LOGNAME+'.Page.signals').warn
	__critical = register_logger(_LOGNAME+'.Page').critical

	def __init__(self, *args, **kwargs):
		self.config_page = kwargs.pop('config_page', None) # fix stupid hack
		#self.link_type = kwargs.pop('link_type')
		super(Page, self).__init__(*args, **kwargs)
		self.imageViewer = None

	def load(self, assets, clear=True, force=False, inject=None,
		     maintain_selection=True, _caller='Assetfile-page'):
		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, _caller))
		self.ENTITY = assets[0]

		filters = {
		    'conditions': {
		        'operator': 'and',
		        'conditions': [
		            ['link_type', 'is', [assets[0]['entity_type']]],
		            [assets[0]['entity_type'].lower()+'_id', 'is', assets[0]['id']]]
		        }
		    }

		self.GRID.load(filters,
		               clear=clear,
		               force=force,
		               inject=inject,
		               _caller=_caller)
		self.widget.setCursor(Qt.ArrowCursor)


	def _on_received_drop(self, view, cell, dropped):
		"""Handle dropped thumbnail"""
		try:
			self.__signal(unicode(dropped))
		except:
			self.__signal('')
		# todo: receive cell or index?
		import qshot.gui.thumbnail.thumbnail as thumbnail
		reload(qshot.gui.thumbnail.thumbnail)
		thumbnail.ASSETFILE_DROP(self, dropped)

	def on_double_clicked(self, view, index):
		# todo: receive cell or index?
		self.__signal('%i/%i' % (index.row(),index.column()))
		import qshot.entities.note.note_sidepanel_scratch as note_scratch
		reload(note_scratch)
		note_scratch.ASSETFILE_onClicked(self, self.widget, view, index)

if __name__=='__main__':
	from qshot import Path
	from qshot.sql.model import Assetfile
	#files = Assetfile.find(Assetfile.path.like('%/design/%'))

	files = Assetfile.find(Assetfile.type=='design')
	for f in files:
		splat = f.path.split('esign/')[-1]
		#print 'design/'+splat
		f.code = f.type+'/'+splat
		f.name = Path(f.path).stem
	Assetfile.commit()


	files = Assetfile.find(Assetfile.type=='reference')
	for f in files:
		splat = f.path.split('reference/')[-1].split('/ref/')[-1].split('/Ref/')[-1].split('/design/')[-1]
		#print 'reference/'+splat
		f.code = 'reference/'+splat
		f.name = Path(f.path).stem
	Assetfile.commit()

	files = Assetfile.find(Assetfile.path.like('%/dailies/%'))
	for f in files:
		splat = f.path.split('dailies/')[-1]
		#print 'design/'+splat
		f.code = 'dailies/'+splat
		f.name = Path(f.path).stem
	Assetfile.commit()