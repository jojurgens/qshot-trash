# -*- coding: utf-8-*-


# ARROWS ➟	➡	➢	➣	➤	➥	➦ ➜	➝	➞	➸	♐	➲	➳

"""
➟	➡	➢	➣	➤	➥	➦
➜	➝	➞	➸	♐	➲	➳
➹	➺	➻	➼	➽	←	↑
↘	↙	↚	↛	↜	↝	↞
↥	↦	↧	↨	➫	➬	➩
↪	↫	↬	↭	↮	↯	↰
↷	↸	↹	↺	↻	↼	↽
⇄	⇅	⇆	⇇	⇈	⇉	⇊
⇑	⇒	⇓	⇔	⇕	⇖	⇗
⇞	⇟	⇠	⇡	⇢	⇣	⇤
⇵	↱	↲	↳	↴	↵	↶
➧	➨	➚	➘	➙	➛
⏎	➴	➵	➶	➷	➸
→	↓	↔	↕	↖	↗
↟	↠	↡	↢	↣	↤
➪	➭	➮	➯	➱	↩
↾	↿	⇀	⇁	⇂	⇃
⇋	⇌	⇍	⇎	⇏	⇐
⇘	⇙	⇚	⇛	⇜	⇝
⇥	⇦	⇧	⇨	⇩	⇪
↗ ↘ ↖ ↙
⤴ ⤵ ↔ ↕ ➡ ↩ ↪
"""
from __future__ import print_function

from __future__ import division
import time
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as QCONFIG
import qshot.icons2 as qicons


def Assetfile_injectValue(self, columnName, entities):
	qshot.constants.REFACTOR_THE_SHIT_OUT_OF_THIS
	qshot.constants.MEDIAVIEWER_INJECT_VALUE # ide navigation
	#self.pageGrid.gridUpdater.injectRows(entities)
	#data = dict((x['id'], x[columnName]) for x in entities)
	ids = [x['id'] for x in self.ENTITY_LIST2]
	cond = {'conditions': {'conditions': [['id','is',ids]]}}
	self.pageGrid.LOADER.reload17()
	self.pageGrid.MODEL.layoutChanged.emit()

from qshot import Path
def resolve_gallery_path(entity, check_exists=True, use_cache=True):
	import qshot.lib.qtemplates as qtp
	exists = None
	first, second = ('path', 'path_origin') if use_cache else ('path_origin', 'path')

	path = qtp.join_rootdir(entity['project']['path_root'], entity[first])
	if check_exists:
		if not Path(path).exists():
			path = qtp.join_rootdir(entity['project']['path_root'], entity[second])
			if not Path(path).exists():
				exists = False
		else:
			exists = True
	if entity['format'] == 'imseq':
		path = Path(path).splitnum('#', join=True)
	return path, exists


def copyGalleryRvLinkShitHack(entity, widget):
	import urllib
	from qshot.qt import QtGui
	path, exists = resolve_gallery_path(entity)
	if exists is False:
		QtGui.QMessageBox.warning(widget, 'No such thing', "Couldn't find %s" % path,
                                  QtGui.QMessageBox.Ok)
		return ''
	else:# http://qlink/?
		if entity['format'] in ('mov', 'imseq'):
			url = 'rvlink://%s' % urllib.quote('-l -play ' +  path)
		else:
			url = 'rvlink://%s' % urllib.quote('-l ' +  path)
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(url)


def openFileComand2016(entity, force_external_app=False, rv=False):
	# Only used by gallery
	import os
	import subprocess
	from qshot import Path
	import qshot.config.environment as qenv
	import qshot.lib.qtemplates as qtp

	path = Path(entity['path'])

	if path.ext2.lower()=='rv':
		cmd = 'start "C:\qvisten_pipeline\programfiles\rv\bin\rv.exe" %s' % path
		os.system(cmd)
		return True, path

	elif rv or str(entity['format']) == 'imseq':
		rv = qenv.get_rv()
		if str(entity['format']) == 'imseq':
			path = qtp.join_rootdir(entity['project']['path_root'], entity['path_origin'])
		if Path(path).exists():
			if str(entity['format']) == 'imseq':
				path = Path(path).splitnum('%', join=True)
			print('"%s" "%s"' % (rv, path))
			subprocess.Popen('"%s" "%s"' % (rv, path))
			return True, path
		else:
			return 'missing', path

	elif entity['format'] == 'movie':
		if not path.exists():
			if not entity['path_origin']:
				return 'missing', path

			path = Path(qtp.join_rootdir(entity['project']['path_root'], entity['path_origin']))
			if not path.exists():
				return 'missing', path

		import qshot.actions.run_script as acrun
		acrun.play_in_vlc(path)
		return True, path

	elif force_external_app:
		os.startfile(path)
		return True, path

	return False, path


if 1:
	def CompleterDelegate_createEditor(self, parent, option, index):

##		widget = QtGui.QComboBox(parent)
##		self._editorShowing = True
##		widget.show()
##		coords = option.rect.getCoords()
##		widget.move(coords[0],coords[1])
##		#return widget
##		li = []
##		li.append("Zero")
##		li.append("One")
##		li.append("Two")
##		li.append("Three")
##		li.append("Four")
##		li.append("Five")
##		widget.addItems(li)
##		return widget


		import qshot.qt.widgets.tabtabtab as cmpl

		self.model = self.parent().model()
		self.index = index

		import qshot.qt.qthelpers as qth

		# oh god, this sucks so bad
		PARENT_TO_WINDOW = 0
		if PARENT_TO_WINDOW:
			window = parent.parent().APP_HACK.window
			self.widget = cmpl.CompleterWidget(window,
                                               option, index,
                                               nodes=self.listGetter(parent, option, index),
                                               default_value=index.data(),
                                               auto_resize=True)

			#get, cell_coordinates relative to viewport, move widget
			coords = option.rect.getCoords()
			point = parent.mapToGlobal(QtCore.QPoint(coords[0], coords[1]))
			self.widget.move(window.mapFromGlobal(point))
		else:
			self.widget = cmpl.CompleterWidget(parent, option, index,
                                               nodes=self.listGetter(parent, option, index),
                                               default_value=index.data(),
                                               auto_resize=True)

			#get, cell_coordinates relative to viewport, move widget
			coords = option.rect.getCoords()
			self.widget.move(coords[0],coords[1])

##			def LKLKLKLK(text):
##				self.widget.move(coords[0],coords[1])
##			self.widget.input.textChanged.connect(LKLKLKLK)

		self.widget.show()
		#self.widget.raise_()

		self.widget.itemSelected.connect(self.onItemSelected)
		self.widget.unknownEntered.connect(self.onUnknownEntered)

		# This tells the delegate's paint method to not draw anything while the
		# editor is showing
		self._editorShowing = True

		# Once the user clicks on a different cell, the view will know that
		# it should close the current editor
		self.parent().DELEGATE_WITH_EDITOR = [index.row(), index.column(), self]

		self.parent().isEditing = True # must be included in all createEditor methods
		return self.widget

def rv_play(input_string):
	"""Play command executed inside Rv"""
	from rv import rvtypes, extra_commands, commands
	commands.addSource(input_string)
	commands.setCacheMode(1)
	commands.play()

THUMBS = {
    'count':0,
    'time': 0
}
"""
def local_thumbnails(thumbnail, thumbOrigWidth):
	'''Very hacky testing copy thumbnails locally. Not at all in use'''
	from qshot import Path
	tm = time.time()
	source = thumbnail['path']
	if '%' in source:
		source = source % thumbOrigWidth
	if not source:
		return "C:/qvisten_pipeline/qshot/icons/gui/transparent.png"
	dest = Path(source.replace('S:/pipeline/qshot_storageX',
		                       'C:/qvisten_pipeline/qshot_storageX'))
	return dest
	if not dest.exists() or dest.older(source):
		try:
			Path(source).copy(dest)
			return "C:/qvisten_pipeline/qshot/icons/gui/transparent.png"
		except:
			return source
	THUMBS['count'] += 1
	THUMBS['time'] += time.time()-tm
	if THUMBS['count'] in(100,200,300,400,500,600,700,800,900,1000,
		                  1100,1200,1300,1400,1500,1600,1700,1800,1900):
		print THUMBS
	return dest
"""


def show_multi_edit_gui(parent_menu):
	columnConfig = parent_menu.first.kolumnConfig

	class Dialog(QtGui.QDialog):
		goBaby = QtCore.Signal(dict)

		def __init__(self, parent, value):
			super(Dialog, self).__init__(parent)
			layout = QtGui.QVBoxLayout(self)
			self.setLayout(layout)

			if columnConfig.datatype=='int':
				self.inputField = QtGui.QSpinBox()
				self.inputField.setMinimum(-999999999)
				self.inputField.setMaximum(999999999)
			elif columnConfig.datatype=='float':
				self.inputField = QtGui.QDoubleSpinBox()
				self.inputField.setMinimum(-999999999.999)
				self.inputField.setMaximum(999999999.999)
			elif columnConfig.datatype in ('str','tags'):
				if columnConfig.lineBreaks:
					self.inputField = QtGui.QPlainTextEdit()
					self.inputField.setMaximumHeight(50)
				else:
					self.inputField = QtGui.QLineEdit()
			elif columnConfig.datatype == 'date':
				self.inputField = QtGui.QDateEdit()

			if value is not	None:
				from qshot.qt.qthelpers import setValue
				setValue(self.inputField, value)
			try:
				self.inputField.selectAll()
			except:
				pass
			self.butt = QtGui.QPushButton('Save')
			self.butt.clicked.connect(self.save)

			layout.addWidget(QtGui.QLabel('Edit selected            '))
			layout.addWidget(self.inputField)
			layout.addWidget(self.butt)

		def save(self, *x):
			import qshot.qt.qthelpers as qth
			self.goBaby.emit({'value': qth.getValue(self.inputField)})
			self.close()

	values = [x[columnConfig.code] for x in parent_menu.selectedEntities()]
	values = list(set(values))
	if len(values)==1:
		value = values[0]
	else:
		value = None

	dialog = Dialog(parent_menu.parent(), value)
	pos = QtGui.QCursor.pos()
	dialog.move(pos)
	dialog.setModal(True)
	dialog.show()

	def save(value):
		print('SAVE', value)
		entity_type = parent_menu.first.sourcedata['entity_type']
		entities = [(entity_type,x.sourcedata['id']) \
                    for x in parent_menu.selected]
		parent_menu.signal_command.emit('save_multiple_sep2014',
                                        {'entities':entities,
                                         'key':columnConfig.code,
                                         'value':value['value'],
                                         'hello': 'show_multi_edit_gui-32313'})
	dialog.goBaby.connect(save)

if 1:
	from qshot.gui.widgets.tagEditor.projex_multitagedit import XMultiTagItem, COPY_PASTE_TAGS, _dbgprnt, XMultiTagCreateItem

	def fuckingTagWidgetPoop( self, tag ):
		"""
		Adds a new tag to the edit.

		:param      tag | <str>

		:return     <bool>
		"""
		self._DESPERATE_BUGFIX_ATTEMPT = True
		## _dbgprnt(1, 'XMultiTagEdit.addTag 1: %s' % tag)
		self._log.debug(tag)
		if ( not (tag and self.isTagValid(tag)) ):
			if self._DESPERATE_BUGFIX_ATTEMPT:
				self.createItem()
				count = self.count()
				index = self.model().index(count-1)
				self.edit(index)
			return False
		if self._DESPERATE_BUGFIX_ATTEMPT:
			current_tags = []
			count = self.count()
			for row in range(count):
				item = self.item(row)
				if not isinstance(item, XMultiTagCreateItem):
					current_tags.append(item.text())
			current_tags.append(tag)

			self.blockSignals(True)
			self.clear()
			self.setTags(current_tags)
##            typingItem = self.item(self.count()-1)
##            typingItem.setFocus()

		else:
			## _dbgprnt(1, '  addTag 2')
			create_item = self.createItem()
			## _dbgprnt(1, '  addTag 3')
			if create_item:
				# The item used for typing into already exists. Insert new tag BEFORE it
				insert_into_row = self.row(create_item)
				insert_into_row = self.count()
				if insert_into_row > 0:
					insert_into_row -= 1
				print(1, '  addTag 4 - insert item at: %s' % insert_into_row)
				self.insertItem(insert_into_row, XMultiTagItem(tag, self))
				## _dbgprnt(1, '  addTag 5 - create_item done')
				create_item.setText('zzzz')
			else:
				# The item used for typing into does NOT exist. Simpy insert
				# the tag, the typing item will be created later when it's
				# needed
				## _dbgprnt(1, '  addTag 6 - addItem, no create: %s' % tag)
				self.addItem(XMultiTagItem(tag, self))

		self.blockSignals(False)

		if ( not self.signalsBlocked() ):
			## _dbgprnt(1, '  addTag 7 - emit tagCreated')
			self.tagCreated.emit(tag)
		## _dbgprnt(1, '  addTag 8 done')

		if self._DESPERATE_BUGFIX_ATTEMPT:
			self.createItem()
			count = self.count()
			index = self.model().index(count-1)
			self.edit(index)

		return False

	from qshot.qt.QtGui import QLineEdit
	def TagEventFFFFFFILTERr(self, object, event):
		"""
		Filters the key press event on the editor object to look for backspace
		key strokes on blank editors to remove previous tags.

		:param      object | <QObject>
		            event | <QEvent>

		:return     <bool> | consumed
		"""
		if event.type() == event.KeyPress:
			## _dbgprnt(
            ##    2, 'XMultiTagEdit.eventFilter.keyPress 1 %s %s'
            ##    % (event.key(), event.key() in (Qt.Key_Tab, Qt.Key_Backtab))
            ##)
			if event.key() == Qt.Key_Backspace:
				self._log.debug('Qt.Key_Backspace')
				is_line_edit = isinstance(object, QLineEdit)
				removed_tags = False
				if not (is_line_edit and object.text()):
					if self.count() > 1:
						self.takeItem(self.count() - 2)
						#object.setFocus()
						removed_tags = True
				if removed_tags:
					self.tagRemoved.emit('poop')
					self.activateEditor()

			elif event.key() in (Qt.Key_Return, Qt.Key_Enter):
				self._log.debug('Qt.Key_Return, Qt.Key_Enter')
				## _dbgprnt(1, 'XMultiTagEdit.eventFilter.keyPress 2 Qt.Key_Return/Key_Enter')
				self.finishEditing(object.text())
				## _dbgprnt(3, 'XMultiTagEdit.eventFilter.keyPress 3, True')
				return True

			elif event.modifiers() == Qt.ControlModifier:
				if event.key() == Qt.Key_A:
					self._log.debug('keyPressEvent Control+A')
					self.selectAll()
					#event.accept()
					return True

				elif event.key() == Qt.Key_C:
					self.copy()
					#event.accept()
					return True

				elif event.key() == Qt.Key_V:
					clipboard = QtGui.QApplication.clipboard()
					for tag in clipboard.text().split(','):
						self.addTag(tag)
					#self._log.debug('keyPressEvent Control+A')
					#self
					#event.accept()
					return True

##            elif event.key() in (Qt.Key_Tab, Qt.Key_Backtab):
##                self._log.debug('Qt.Key_Tab')
##                self.completer.complete()
##                self.finishEditing(object.text())
##                return True


		## _dbgprnt(3, 'XMultiTagEdit.eventFilter.keyPress 4, False')
		return False
