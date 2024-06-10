import sys, os
#from typing import List
import datetime as dt
import qshot
from qshot.qt.QtCore import Signal, Qt
from qshot.qt.QtGui import (
	QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
    QLineEdit, QListWidget, QListWidgetItem, QApplication, QMenu
)
import qshot.qt.qthelpers as qth
from qshot.sql.model import User

class BookmarkController:
	def __init__(self, user_id=None):
		self.user_id = user_id or qshot.LoggedInUser.id
		self.bookmarks = self.get_bookmarks()

	def fetch_user(self):
		# type: () -> User
		return User.find_one(User.id==self.user_id)

	def save_boomarks(self):
		user = self.fetch_user()
		user.update_data({'folder_bookmarks': self.bookmarks}, commit=True)

	def get_bookmarks(self):
		return self.fetch_user().get_data().get('folder_bookmarks', [])

	def add_bookmark(self, path):
		if path not in self.bookmarks:
			self.bookmarks.append(path)
			self.save_boomarks()

	def rename_bookmark(self, old_path, new_path):
		if old_path in self.bookmarks and new_path:
			index = self.bookmarks.index(old_path)
			self.bookmarks[index] = new_path
			self.save_boomarks()

	def remove_bookmark(self, path):
		if path in self.bookmarks:
			self.bookmarks.remove(path)
			self.save_boomarks()

	def reorder_bookmarks(self, new_order):
		self.bookmarks = new_order
		self.save_boomarks()

	def reset_bookmarks(self):
		user = self.fetch_user()
		user.set_data({'folder_bookmarks': ['S:\\pipeline\\resources\\filetypes']}, commit=True)

class BookmarkDialog(QDialog):
	itemAdded = Signal(str)
	itemRenamed = Signal(str, str)
	itemRemoved = Signal(str)
	itemReordered = Signal(list)
	itemOpened = Signal(str)

	def __init__(self, parent=None):
		QDialog.__init__(self, parent)
		self.setWindowTitle("Folder List Dialog")
		self.layout = QVBoxLayout(self)

		self.listWidget = QListWidget(self)
		self.listWidget.itemDoubleClicked.connect(self.openItem)
		self.layout.addWidget(self.listWidget)

		self.inputLine = QLineEdit(self)
		self.layout.addWidget(self.inputLine)

		self.buttonLayout = QHBoxLayout()
		self.buttons = {}

		for label, callback in [
			('Add', self.addItem),
			('Rename', self.renameItem),
			('Remove', self.removeItem),
			('Move Up', self.moveUp),
			('Move Down', self.moveDown),
			('Open', self.openItem),
		]:
			self.buttons[label] = QPushButton(label, self)
			self.buttons[label].clicked.connect(callback)
			self.buttonLayout.addWidget(self.buttons[label])
		"""
		self.addButton = QPushButton("Add", self)
		self.addButton.clicked.connect(self.addItem)
		self.buttonLayout.addWidget(self.addButton)

		self.renameButton = QPushButton("Rename", self)
		self.renameButton.clicked.connect(self.renameItem)
		self.buttonLayout.addWidget(self.renameButton)

		self.removeButton = QPushButton("Remove", self)
		self.removeButton.clicked.connect(self.removeItem)
		self.buttonLayout.addWidget(self.removeButton)

		self.moveUpButton = QPushButton("Move Up", self)
		self.moveUpButton.clicked.connect(self.moveUp)
		self.buttonLayout.addWidget(self.moveUpButton)

		self.moveDownButton = QPushButton("Move Down", self)
		self.moveDownButton.clicked.connect(self.moveDown)
		self.buttonLayout.addWidget(self.moveDownButton)

		self.openButton = QPushButton("Open", self)
		self.openButton.clicked.connect(self.openItem)
		self.buttonLayout.addWidget(self.openButton)
		"""
		if qshot._DEBUG24:
			self.buttons['menu'] = QPushButton("Menu", self)

			menu = BookmarkMenu(self, lambda: 'foo')
			self.buttons['menu'].setMenu(menu)
			self.buttonLayout.addWidget(self.buttons['menu'])

		self.layout.addLayout(self.buttonLayout)

		self.setLayout(self.layout)

	def populateList(self, items):
		self.listWidget.clear()
		for item in items:
			self.listWidget.addItem(item)

	def addItem(self):
		itemText = self.inputLine.text()
		if itemText:
			self.listWidget.addItem(itemText)
			self.itemAdded.emit(itemText)
			self.inputLine.clear()

	def renameItem(self):
		currentItem = self.listWidget.currentItem()
		if currentItem:
			oldName = currentItem.text()
			newName = self.inputLine.text()
			if newName:
				currentItem.setText(newName)
				self.itemRenamed.emit(oldName, newName)
				self.inputLine.clear()

	def removeItem(self):
		currentItem = self.listWidget.currentItem()
		if currentItem:
			itemText = currentItem.text()
			row = self.listWidget.row(currentItem)
			self.listWidget.takeItem(row)
			self.itemRemoved.emit(itemText)

	def moveUp(self):
		currentRow = self.listWidget.currentRow()
		if currentRow > 0:
			currentItem = self.listWidget.takeItem(currentRow)
			self.listWidget.insertItem(currentRow - 1, currentItem)
			self.listWidget.setCurrentItem(currentItem)
			self.emitReorderSignal()

	def moveDown(self):
		currentRow = self.listWidget.currentRow()
		if currentRow < self.listWidget.count() - 1:
			currentItem = self.listWidget.takeItem(currentRow)
			self.listWidget.insertItem(currentRow + 1, currentItem)
			self.listWidget.setCurrentItem(currentItem)
			self.emitReorderSignal()

	def emitReorderSignal(self):
		items = [self.listWidget.item(i).text() for i in range(self.listWidget.count())]
		self.itemReordered.emit(items)

	def openItem(self):
		currentItem = self.listWidget.currentItem()
		if currentItem:
			path = currentItem.text()
			self.itemOpened.emit(path)
			if os.path.isdir(path):
				os.startfile(path)

class BookmarkMenu(QMenu):
	bookmarkSelected = Signal(str)

	def __init__(self, parent, pathGetter):
		QMenu.__init__(self, parent)
		self.pathGetter = pathGetter
		self.controller = BookmarkController()

	def showEvent(self, event):
		self.clear()
		path = self.pathGetter()

		for bm in self.controller.get_bookmarks():
			self.addAction(bm, lambda pth=bm: self.bookmarkSelected.emit(pth))
		self.addSeparator()
		qth.makeAction(
			self, "Add Current Folder", lambda: self.controller.add_bookmark(path)
		)
		qth.makeAction(self, "Edit Bookmarks...", self.edit)

	def edit(self):
		dialog = _make_dialog(self.parent(), self.controller)
		dialog.show()

def create_app(parent=None, user_id=None):
	app = QApplication(sys.argv)
	dialog = BookmarkDialog(parent)
	controller = BookmarkController(user_id)
	dialog = _make_dialog(parent, controller)
	dialog.show()
	sys.exit(app.exec_())

def _make_dialog(parent, controller):
	dialog = BookmarkDialog(parent)
	dialog.populateList(controller.get_bookmarks())

	dialog.itemAdded.connect(controller.add_bookmark)
	dialog.itemRenamed.connect(controller.rename_bookmark)
	dialog.itemRemoved.connect(controller.remove_bookmark)
	dialog.itemReordered.connect(controller.reorder_bookmarks)
	return dialog


if __name__ == "__main__":
	create_app()  # Replace with actual user_id
