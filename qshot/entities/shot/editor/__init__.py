"""

class ShotEditorModel(TreeModel):
	"" Custom version of qgrid model, to hadk into the save system ""
	def setData(self, index, newValue, role):
		self._log.debug('')

##		if self.DESTROYED:
##			qshot.RAISE_HELL('object is destroyed')

		item = index.internalPointer()
		if item.isGroupingRow:
			return

		rowObjectX = item.rowObject
		rowDataX = rowObjectX._rowSourceData18
		colConfigX = self.COLUMNS._getColumn(index.column())

		if rowDataX[colConfigX.code] == newValue:
			self._log.debug('Data not changed. Abort setting model data')
			return

		if hasattr(colConfigX, 'validateColumn'):
			success, newValue, msg = colConfigX.validateColumn(self._controller.parent(),
			                                                   rowDataX, newValue)
			if not success:
				self._log.debug('Column validation failed')
				return

		"" "
		The model is NOT updated here, as would be the usual Qt workflow.
		Instead, the model.modelDataEdited signal is picked up by
		entity_grid.Grid._onDataChanged(), which calls api.set_column_value().
		The result is passed on to GridUpdater.updateChangedColumn().

		In the future we should reimplement normal updating of the model here,
		to make it work outside Qshot

		self.modelDataEdited.emit({'column': colConfigX.code,
		                           'rows':   [rowDataX],
		                           'value':  newValue,
		                           'caller': 'Model.setData'})
							   classes = {'Model': ShotEditorModel},
							   """