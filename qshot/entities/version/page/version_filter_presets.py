import datetime as dt
import qshot
from qshot.qt import QtCore, QtGui, Qt

PRESETS = {
    'animation_review': {
        'step': ['Layout', 'Block', 'Anim'],
        'task': {'clause_operator': 'is',
                 'clauses': [{'operator': 'is', 'status': ['view', 'rev'], 'step': 'anim'},
                             {'operator': 'is', 'status': ['view', 'rev'], 'step': 'layout'},
                             {'operator': 'is', 'status': ['view', 'rev'], 'step': 'block'}],
                 'group_operator': 'any'},
        'date': {'conditions': [{'conditions': [['newest',
                                                 'larger_or_equal',
                                                 '2018-10-01 00:00:00']],
                                 'operator': 'all'}],
                 'operator': 'any'}
        }
    }

def presetMenuChanged(self):
	presetName = self.presetCombo.currentText().lower().replace(' ', '_')
	preset = PRESETS['animation_review']
	stepBox, dateBox, taskBox = self.boxes['step'],  self.boxes['dates'], self.boxes['tasks']
	if presetName=='none':
		stepBox.clear_selection(blockSignals=True)
		taskBox.clear_selection(blockSignals=True)
		dateBox.clear_selection(blockSignals=True)
	else:
		stepBox.apply_settings(preset['step'])
		taskBox.content.applySettings(preset['task'])

		previous_monday = h.days_in_week(offset=0)[0]


		fromDate =
		dt.datetime.strptime(string, format)
		self = dateBox
		self.gui.w_from_date.setDate(QtCore.QDate.currentDate())
		self.gui.w_until_date.setDate(QtCore.QDate.currentDate())

	QtGui.QApplication.processEvents()
