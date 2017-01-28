
from qshot.qt.color import Color2


def setColumnColors(self):
	named = self.columns_by_name

	# Editorial colors
	for colData in self.columns:
		if colData.get('columnGroup') == 'Editorial':
			colData['backgroundColor2016'] = {'dark': (72,63,77)}
			
		if colData.get('columnGroup') == 'Shoot Data': # knerten hack
			colData['backgroundColor2016'] = {'dark': (64,59,51)}

	# Should have some way to distinguish frame numbers from timecode, but never mind
	for cn in ('edit_in edit_out edit_in_tc edit_out_tc'
              ' edit_in edit_out edit_in_tc edit_out_tc').split(' '):
		if cn in named:
			named[cn]['textColor'] = Color2('lightBlue')

	for cn in ('cut_in cut_out source_in source_out'
               ' cut_in_tc cut_out_tc source_in_tc source_out_tc').split(' '):
		if cn in named:
			named[cn]['textColor'] = Color2('#99ff99')

	for cn in ('cut_duration seconds length_xsheet length_real').split(' '):
		if cn in named:
			named[cn]['textColor'] = Color2('orange')