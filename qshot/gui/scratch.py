def set_url(self, **kwargs):
	widget = self.gui.url
	try:
		filters = kwargs['filters']
		if filters.get('text_search')=='':
			del(filters['text_search'])

		url = 'qshot://{projectname}/{page_type}/filters={filters}'.format(**kwargs)
		widget.setText(url)

		import pprint
		widget.setToolTip(pprint.pformat(filters))
	except Exception as err:
		widget.setText(repr(err))



def shot_solan_filters(self, filters):
	from qshot.qt.qthelpers import getValue
	box = self.boxes['sm_misc']
	values = {
	'location':     ['is', getValue(box.f_location)],
	'sm_puppet':    ['contains', getValue(box.f_sm_puppet)],
	'sm_prop_anim': ['contains', getValue(box.f_sm_prop_anim)],
	'time_of_day':  ['is', getValue(box.f_time_of_day)],
	'sm_anm_source':['is', getValue(box.f_sm_anm_source)],
	'sm_breakdown_status': ['is', getValue(box.f_sm_breakdown_status)]
	}
	#'has_dialogue': getValue(box.f_has_dialogue),

	conditions = filters['conditions']['conditions']

	for k, (operator, value) in values.items():
		if value:
			conditions.append([k, operator, value])

	dialogue = getValue(box.f_has_dialogue)
	if dialogue=='?':
		conditions.append(['has_dialogue', 'is', None])
	if dialogue=='Yes':
		conditions.append(['has_dialogue', 'is', True])
	if dialogue=='No':
		conditions.append(['has_dialogue', 'is', False])


	import qshot.gui.pages.details_config as dconfig

	searchText = box.textSearch.text()
	if searchText:
		name = getValue(box.textSearchCombo)
		code = [c for n,c in dconfig.TEXTSEARCH_COLUMNS if n==name][0]

		if searchText=='/':
			conditions.append([code, 'is_null', None])
		else:
			conditions.append([code, 'contains', searchText])

	return filters


from qshot.qt import QtCore, QtGui, Qt

def shot_solan_vfx_filters(self):
	comparision = self.gui.combo_comparison.currentText()
	match_how = 'all'
	if self.gui.rb_match_any.isChecked():
		match_how = 'any'

	entries = []
	for name, widget in self.gui.__dict__.items():
		name = name.replace('f_','')
		if isinstance(widget, QtGui.QCheckBox) and widget.isChecked():
			entries.append(([name, comparision, True]))

	searchText = self.gui.f_sm_vfx.text()
	if searchText == '/':
		entries.append(['sm_vfx', 'is_null', None])
	elif searchText:
		entries.append(['sm_vfx', 'contains', searchText])

	if self.gui.f_sm_mattepaint.getValue():
		entries.append(self.gui.f_sm_mattepaint.getCondition())

	conditions = {
        'operator': match_how,
        'conditions': entries
    }
	return conditions