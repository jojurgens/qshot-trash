import datetime as dt
import qshot
from qshot import constants as c
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.lib.helpers as h

PRESET_NAMES = [
    'Animation Review',
    'Lighting Review',
    'Vfx Review',
    'Render Review',
    'Comp Review'
    ]

PRESETS = [
    {
        'code': 'animation_review',
        'name': 'Animation Review',
        'filters': {
            'step': ['Layout', 'Block', 'Anim'],
            'task': {'clause_operator': 'is',
                     'group_operator': 'any',
                     'clauses': [{'operator': 'is', 'status': ['view', 'rev'], 'step': 'anim'},
                                 {'operator': 'is', 'status': ['view', 'rev'], 'step': 'layout'},
                                 {'operator': 'is', 'status': ['view', 'rev'], 'step': 'block'}]},
            ##'date': {'conditions': [{'conditions': [['newest',
            ##                                         'larger_or_equal',
            ##                                         '2018-10-01 00:00:00']],
            ##                         'operator': 'all'}],
            ##         'operator': 'any'}
            }
    },{
        'code': 'lighting_review',
        'name': 'Lighting Review',
        'filters': {
            'step': ['Light'],
            'task': {'clause_operator': 'is',
                     'group_operator': 'any',
                     'clauses': [{'operator': 'is', 'status': ['view', 'rev'], 'step': 'light'}]}}
    },{
        'code': 'vfx_review',
        'name': 'Vfx Review',
        'filters': {
            'step': ['Vfx'],
            'task': {'clause_operator': 'is',
                     'group_operator': 'any',
                     'clauses': [{'operator': 'is', 'status': ['view', 'rev'], 'step': 'vfx'}]}}
    },{
        'code': 'render_review',
        'name': 'Render Review',
        'filters': {
            'step': ['Render'],
            'task': {'clause_operator': 'is',
                     'group_operator': 'any',
                     'clauses': [{'operator': 'is', 'status': ['view', 'rev'], 'step': 'render'}]}}
    },{
        'code': 'comp_review',
        'name': 'Comp Review',
        'filters': {
            'step': ['Comp'],
            'task': {'clause_operator': 'is',
                     'group_operator': 'any',
                     'clauses': [{'operator': 'is', 'status': ['view', 'rev'], 'step': 'vfx'}]}}
    }
]

def presetMenuChanged(self):
	presetName = self.presetCombo.currentText()
	stepBox, dateBox, taskBox = (self.boxes['step'],
	                             self.boxes[c.sb_date2],
	                             self.boxes[c.sb_tasks])
	#for box in self.boxes.values():
	#	box.clear_selection(blockSignals=True)
	self.clearGuiFilters()

	if presetName != 'None':
		preset = [x for x in PRESETS if x['name']==presetName][0]['filters']
		if preset.get('step'):
			stepBox.appPrefs_boxApplyState({'listWidgetSelection': preset['step']})
			stepBox.listWidget.repaint()
		if preset.get('task'):
			taskBox.content.appPrefs_boxApplyState(preset['task'])

		# DATE STUFF - move this to class
		if not dateBox.gui.enable_filters.isChecked():
			#today
			#monday = h.days_in_week(offset=0)[0]
			#previous_monday = QtCore.QDate(previous_monday)
			date = dt.datetime.now().date() - dt.timedelta(days=5)

			dateBox.gui.w_start_date.setDate(date)
			dateBox.gui.w_end_date.setDate(dt.datetime.now())
			qth.setValue2(dateBox.gui.enable_filters, True)
			qth.setValue2(dateBox.gui.w_before_after, 2)
			if hasattr(dateBox.gui, 'w_finished'):
				# probably removed from ui
				qshot.RAISE_HELL('dateBox.gui.w_finished')
				qth.setValue2(dateBox.gui.w_finished, True)
			dateBox.setActive(True)
		#dateBox.gui.widget.setEnabled(True)
		#dateBox.gui.w_before_after.setEnabled(True)
		#dateBox.gui.w_until_date.setEnabled(True)

	self.setDefaultCollapseState()
	self.refreshClearButtons()
	QtGui.QApplication.processEvents()
	self.DADDY.sidebar_filters_changed.emit()
