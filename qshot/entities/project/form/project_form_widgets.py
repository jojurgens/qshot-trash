import qshot.gui.form.form_widgets
from qshot.config.projects import project_departments


class DepartmentCombo(qshot.gui.form.form_widgets.FormComboBox):

	def __init__(self, parent):
		super(DepartmentCombo, self).__init__(
			parent,
			updateListWithEdit = False,
			firstEmpty = True,
			displayKey = 'label',
			valueKey = 'value'
		)
		self._departments = project_departments()
		self._departmentDict = {x['label']: x['value'] for x in self._departments}
		self.fill(self._departments)

	def setValue2023(self, value):
		if value in (None, 0, '', '0'):
			self.setCurrentIndex(0)
		else:
			entry = [x for x in self._departments if x['value']==int(value)][0]
			self.setCurrentIndex(entry['order'])

	def onIndexChanged(self, value):
		text = self.currentText()
		if text in self._departmentDict:
			self.formValueChanged.emit(self, str(self._departmentDict[text]))
		else:
			self.formValueChanged.emit(self, '')

	def addItem(self, *x):
		self._log.nag(repr(x[0]))
		super(DepartmentCombo, self).addItem(*x)

	def getValue(self):
		text = self.currentText()
		return self._departmentDict.get(text, None)