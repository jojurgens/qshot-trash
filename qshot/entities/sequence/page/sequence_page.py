import qshot.entities.shot.page.shot_page as shot_page
import qshot.entities.sequence.page.sequence_menu as sequence_menu

class Page(shot_page.Page):
	page_type = 'Sequence'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': sequence_menu.ViewContextMenu,
	        'GridContextMenuX_module': sequence_menu
	    },
	    'config': {
	        'auto_load': True,
	        'has_sidebar': False,
	        'has_subtabs': True,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}

	def _auto0000_lo00000ad(self):
		self.load(_caller='_auto_load')



if __name__=='__main__':
	from qshot.qt import QtGui, QtCore
	class LILI(QtGui.QLineEdit):
		def __init__(self, parent):
			super(LILI, self).__init__(parent)
			#def __dirCompleter(self):
			# completer = TagsCompleter(self.addPathEdit, self.xmlDataObj.xmlData().values())
			dirModel = QtGui.QFileSystemModel()
			dirModel.setRootPath(QtCore.QDir.currentPath())
			dirModel.setFilter(QtCore.QDir.AllDirs | QtCore.QDir.NoDotAndDotDot | QtCore.QDir.Files)
			dirModel.setNameFilterDisables(0)
			completer = QtGui.QCompleter(dirModel,self)
			completer.setModel(dirModel)
			print dir(completer)
			completer.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
			self.setCompleter(completer)

	app = QtGui.QApplication([])
	w = LILI(None)
	w.show()
	app.exec_()