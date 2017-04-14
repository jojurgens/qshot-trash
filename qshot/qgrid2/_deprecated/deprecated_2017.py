class TreeItem(object):
	# 2016 - FastGrid branch has insertChildren method here
	def insertItem(self, item, parent=None, position=None):
		# 2016-01-02 - we DONT use standard TreeItem.insertChildren method
		if position is None:
			position = parent.childCount()
		if position < 0 or position > len(self.childItems):
			return False

		self.childItems.insert(position, item)
		if parent:
			item.parentItem = parent
		return item


	def appendChild(self, item):
		if not item:
			item
		self.childItems.append(item)

class _TreeModelCore:
	def setData(self, index, newValue, role):

#		if qsconfig.PRINT_SETTING_DATA:
#			print '$edit: model.setData 1'
#		# fastgrid removed
#		"""
###-		if role == Qt.FontRole: # why? probably bullshit
###-			font = QtGui.QFont()
###-			font.setPointSize(26)
###-			font.setBold(True)
###-			return font"""

		if role != Qt.EditRole:
			return False

		treeItem = self.getItem(index, 'setData') # TreeItem
		cell = treeItem.getRowCell(index)
		#cellData = self.getItem(index).itemData[index.column()]
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 2'

		valid, newValue, message = cell.validate(newValue)
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 3'
		if not valid:
			QtGui.QMessageBox.warning(self.controller.VIEW, 'Validation Error',
			                          message, QtGui.QMessageBox.Ok)
			return
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 4'

		if cell.value_edit == newValue:
			return False
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 5'

		# qshot specific - extract

		# Emit the data changed signal, which will be picked up by someone...?
		self.__debug('emit DATA_EDITED')
		self.DATA_EDITED.emit(colConfigX,  rowDataX, newValue, int(time.time()))
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 6'

		# todo: wait for ok signal from EntityPage, *then* do the insert?
		# task deprecate
		# TODO: Set value here; Wait for signal when thing is saved for real
		if cell._columnConfig.datatype not in ('task', 'task2'):
			# todo: Need setValue method on cell that can take value as argument
			cell.value = newValue
			cell.setCellData()
			self.dataChanged.emit(index, index)
		if qsconfig.PRINT_SETTING_DATA:
			print '$edit: model.setData 7'

		return True