from qshot.entities.project.page.project_details_scratch_orig import *

def get_values(self):
	values = {}
	fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
                  if name.startswith('f_'))
	for name, widget in fields.items():
		if is_enabled(widget):
			values[name] = qth.getValue(widget)

	if not self.gui.start_date_enable.checkState() and 'start_date' in values:
		del(values['start_date'])
	if not self.gui.due_date_enable.checkState() and 'due_date' in values:
		del(values['due_date'])


	if values['year']:
		values['year'] = int(values['year'])

	cleaned = {}
	for k, v in values.items():
		if v=='multiple values':
			continue

		if self.initial_values and self.initial_values[0].get(k) == v:
			continue

		if v==-1: # no_value break
			'no_value break'
		if v in (-1, '', qshot.NO_VALUE):
			v = None

		cleaned[k] = v

	if 'fps' in cleaned:
		cleaned['fps'] = int(cleaned['fps'])

	cleaned['id'] = values['id']
	return cleaned




