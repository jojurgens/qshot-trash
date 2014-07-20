def set_url(self, **kwargs):
	from copy import deepcopy
	widget = self.gui.url
	try:
		ffilters = kwargs['filters']
		filters = deepcopy(kwargs['filters'])
		if 'conditions' in filters:
			def del_id(entry):
				if isinstance(entry, list):
					for x in entry:
						del_id(x)
				else:
					if 'uid' in entry:
						del(entry['uid'], entry['what'])
					if 'conditions' in entry:
						del_id(entry['conditions'])
			del_id(filters['conditions'])


		if filters.get('text_search')=='':
			del(filters['text_search'])

		url = 'qshot://{projectname}/{page_type}/filters={filters}'.format(**kwargs)
		widget.setText(url)

		import pprint
		widget.setToolTip(pprint.pformat(filters))
	except Exception as err:
		widget.setText(repr(err))



def shot_solan_filters(self, ID):
	from qshot.qt.qthelpers import getValue
	values = {
	'location':     ['is', getValue(self.f_location)],
	'sm_puppet':    ['contains', getValue(self.f_sm_puppet)],
	'sm_prop_anim': ['contains', getValue(self.f_sm_prop_anim)],
	'time_of_day':  ['is', getValue(self.f_time_of_day)],
	'sm_anm_source':['is', getValue(self.f_sm_anm_source)],
	'sm_breakdown_status': ['is', getValue(self.f_sm_breakdown_status)]
	}
	#'has_dialogue': getValue(self.f_has_dialogue),

	entries = []
	url = []
	#filters['entries']['entries']

	for k, (operator, value) in values.items():
		if value:
			entries.append([k, operator, value])
##			url.append('%s:%s:%s' % (k, operator, value))

	dialogue = getValue(self.f_has_dialogue)
	if dialogue=='?':
		entries.append(['has_dialogue', 'is', None])
##		url.append('has_dialogue:is:None')
	if dialogue=='Yes':
		entries.append(['has_dialogue', 'is', True])
##		url.append('has_dialogue:is:True')
	if dialogue=='No':
		entries.append(['has_dialogue', 'is', False])
##		url.append('has_dialogue:is:False')

	import qshot.gui.pages.details_config as dconfig

	searchText = self.textSearch.text()
	if searchText:
		name = getValue(self.textSearchCombo)
		code = [c for n,c in dconfig.TEXTSEARCH_COLUMNS if n==name][0]

		if searchText=='/':
			entries.append([code, 'is_null', None])
##			url.append('code:is_null:None')
		else:
			entries.append([code, 'contains', searchText])
##			url.append('code:contains:'+searchText)

	if entries:
		filters = {
		    'operator': 'all',
		    'uid': ID,
##		    'url': '&'.join(url),
		    'what': 'shot_solan_filters',
		    'conditions': entries
		}
	else:
		filters = {}
	if ID:
		self.current_filters = filters
	return filters


from qshot.qt import QtCore, QtGui, Qt

def shot_solan_vfx_filters(self, ID):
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

	if entries:
		return {
		    'operator': match_how,
		    'uid': ID,
		    'what': 'shot_solan_vfx',
		    'conditions': entries
		}
	return []