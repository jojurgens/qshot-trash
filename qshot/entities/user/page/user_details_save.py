# -*- coding: utf-8-*-
from qshot.qt import QtCore, QtGui
import qshot.qt.qthelpers as qth
from qshot.sql.model import Project
#from copy import deepcopy
import pprint

def is_spinBox(widget):
	return isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox))

def set_values(self, rows):
	if not rows:
		clear(self)
		return
	self.multi_selected = len(rows)>1
	self.initial_values = rows

	set_multi_enable_state(self)

	#def set_values(gui, data):
	fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
                  if name.startswith('f_'))

	for name, widget in fields.items():
		if name=='id':
			continue
		if 'path' in name:
			name
		if name in rows[0]:
			if widget.whatsThis()=='single_entity_save' and self.multi_selected:
				if is_spinBox(widget):
					qth.setValue(widget, -1)
				else:
					qth.setValue(widget, '')
			else:
				set_widget_value(self, name, widget, rows)
		else:
			print 'fuck off', name

##	path_fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
##                  if name.startswith('f_path'))

	if hasattr(self.gui,'title_label'):
		if self.multi_selected:
			self.gui.title_label.setText('%i Projects selected'%len(rows))
		else:
			name, year = rows[0]['name'], rows[0]['year']
			if year and year not in name:
				name = '%s (%s)' % (name, year)
			self.gui.title_label.setText(name)

	self.gui.f_id.setText(','.join(map(str, [row['id'] for row in rows])))


def set_widget_value(self, name, widget, rows):
	if self.multi_selected:
		values = [row[name] for row in rows]
		multiple_values = not all([v==values[0] for v in values[1:]])
		if multiple_values:
			if isinstance(widget, QtGui.QLineEdit):
				widget.setText('multiple values')

			elif isinstance(widget, QtGui.QComboBox):
				widget._QCombo_setMultiValue(widget, True)

			else:
				print 'multiple_values', name, widget
		else:
			if isinstance(widget, QtGui.QComboBox):
				widget._QCombo_setMultiValue(widget, False)
			qth.setValue(widget, rows[0][name])

	else:
		value = rows[0][name]

		if isinstance(widget, QtGui.QComboBox):
			widget._QCombo_setMultiValue(widget, False)
			if value is None:
				value = '' # set to empty (first) combo item

		if is_spinBox(widget) and value is None:
			qth.setValue(widget, -1)
		elif isinstance(widget, QtGui.QDateEdit)\
		     and value is None:
			widget.setDate(QtCore.QDate.currentDate())
		else:
			qth.setValue(widget, value)


def set_multi_enable_state(self):
	for w in self.single_save_widgets:
		w.setDisabled(self.multi_selected)


def is_enabled(widget):
	if isinstance(widget, (QtGui.QLineEdit, QtGui.QComboBox)):
		return widget.isEnabled()
	return widget.isEnabled()


def clear(self):
	fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
                  if name.startswith('f_'))
	self.setting_initial_values = True

	for name, widget in fields.items():
		if isinstance(widget, QtGui.QLineEdit):
			qth.setValue(widget, '')
		elif isinstance(widget, QtGui.QComboBox):
			qth.setValue(widget, 0)
		elif isinstance(widget, QtGui.QSpinBox):
			qth.setValue(widget, -1)

	self.setting_initial_values = True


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

	cleaned = {}
	for k, v in values.items():
		if v=='multiple values':
			continue

		if self.initial_values and self.initial_values[0].get(k) == v:
			continue

		if v==-1: # no_value break
			print 'no_value break 3839833'
		if v in (-1, '', qshot._NO_VALUE):
			v = None

		cleaned[k] = v

	if 'fps' in cleaned:
		cleaned['fps'] = int(cleaned['fps'])

	cleaned['id'] = values['id']
	return cleaned

def create(self, values):
	if not values['code']:
		if values['name']:
			import qshot.lib.helpers as h
			values['code'] = 'HACK' + h.str_safe(values['name'])
			qth.setValue(self.gui.f_code, values['code'])
		else:
			QtGui.QMessageBox.information(self.gui.tabWidget_2,
			                'Error', 'Name and/or Code not set',
			                QtGui.QMessageBox.Ok)
			return

	PROJECT = Project(**values)

	Project.session.add(PROJECT)
	Project.session.commit()
	#self.created_new_fucker.
	self.gui.f_id.setText(str(PROJECT.id))
	return [PROJECT.extract()]


def save(self, parent_gui, values):
	db_ids = values.pop('id')
	if not db_ids:
		new_projects = create(self, values)
		if not new_projects:
			return
		assert isinstance(new_projects, list)
		self.project_details_new.emit(new_projects)
		return None
	else:
		db_ids = map(int, db_ids.split(','))

	projects = Project.query().filter(Project.id.in_(db_ids)).all()

	changed = []
	result_text = []

	for PROJECT in projects:
		#changed.setdefault(PROJECT.id, {})
		for k, v in values.items():
			if not hasattr(PROJECT, k):
				print 'no attr on project:',k
				continue
			original_value = getattr(PROJECT, k, None)

			if v==-1: # no_value break
				print 'no_value break 3938'
			if v in (-1, qshot._NO_VALUE):
				'dont do nothing'
				continue

			if v in ('',None) and original_value in ('',None):
				continue
			elif v != original_value:
				name = PROJECT.name or PROJECT.code
				try:
					if isinstance(original_value, basestring) and len(original_value)>20:
						original_value = original_value[:20]+'...'
					vv = v
					if isinstance(vv, basestring) and len(vv)>20:
						vv = vv[:20]+'...'

					result_text.append(u"Changed <i>{k}</i> on <b>{name}</b> from <b>{original_value}</b> to <b>{v}</b>"\
					                   .format(**locals()))
				except:
					result_text.append(u"{0}.{1}: unicode error".format(name, k, original_value,v))

				setattr(PROJECT, k, v)
				changed.append((PROJECT.ID, k, v))

	if not changed:
		show_message(self.gui.scrollAreaWidgetContents_2,
		             ['No changes to save'], 1000)
		return
	else:
		PROJECT.session.commit()

	if len(result_text)>10:
		result_text_length = len(result_text)
		if result_text_length>10:
			result_text = result_text[:10]
		result_text.append('%i more...'%(result_text_length-10))
		result_text.insert(0, 'Saved %i values'%result_text_length)
	self.show_info_popup.emit(result_text, 3000)
	return changed



def show_message(widget, lines, timeout=2000):
	from qshot.qt.gpl.message import PopupMessageWidget
	popup = PopupMessageWidget(widget)
	popup.showMessage('<br>'.join(lines), timeout=timeout)
	popup.updatePosition(QtCore.QPoint((widget.x()+20),10))
	return popup




