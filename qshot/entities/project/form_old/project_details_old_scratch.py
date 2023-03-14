# -*- coding: utf-8-*-

# Absolute crap code. Most of this is deprecated or should be

from qshot.qsix import basestring, unicode, long, map2, range2

import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
from qshot.sql.model import Project
from qshot import Path
import pprint

from qshot import loggers
LOG = loggers.getLogger(__name__)


def is_spinBox(widget):
	return isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox))

def load(self, rows, blockSignals=False):
	LOG.debug('set values on %i rows'%len(rows))
	if not rows:
		clear(self)
		return

	self.multi_selected = len(rows)>1

	set_multi_enable_state(self)

	#def load(gui, data):
	fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
                  if name.startswith('f_'))

	for name, widget in fields.items():
		if name=='id':
			continue
		if name in rows[0]:
			if widget.whatsThis()=='single_entity_save' and self.multi_selected:
				if is_spinBox(widget):
					qth.setValue(widget, -1, blockSignals)
				else:
					qth.setValue(widget, '', blockSignals)
			else:
				set_widget_value(self, name, widget, rows, blockSignals)

	if self.SIDEBAR:
		if self.multi_selected:
			self.thumbnail.id = None
			self.thumbnail.setAcceptDrops(False)
		else:
			self.thumbnail.setAcceptDrops(True)
			self.thumbnail.id = rows[0]['id']

	self.set_title(rows)

	try:
		self.gui.f_id.blockSignals(True)
		self.gui.f_id.setText(','.join(map2(str, [row['id'] for row in rows])))
		self.gui.f_id.blockSignals(False)
	except:
		LOG.debug('missing id field')

	# Refresh gui and end busyCursor before loading webView.
	# It feels faster
	self.setCursor(Qt.ArrowCursor)
	LOG.debug('processEvents')
	QtGui.QApplication.processEvents() # hm, messes w notes?
	LOG.debug('processEvents done')


def set_widget_value(self, name, widget, rows, blockSignals=False):
	LOG.debug(name)
	value = rows[0][name]
	multiple_values = False
	widget.blockSignals(blockSignals)
	if self.multi_selected:
		values = [row[name] for row in rows]
		multiple_values = not all([v==values[0] for v in values[1:]])
		multiple_values = not all([v in (False, None) for v in values])

		if multiple_values:
			#if name=='year':
			#	widget.setEnabled(False)

			if isinstance(widget, QtGui.QLineEdit):
				widget.setText('multiple values')

			elif isinstance(widget, QtGui.QCheckBox):
				widget.setTristate(True)
				widget.setCheckState(Qt.PartiallyChecked)
				text = (widget.text()+' (multiple values)')\
				    .replace(' (multiple values) (multiple values)',' (multiple values)')
				widget.setText(text)
				#widget.setStyleSheet('color: rgb(166,166,166)')
				widget.setEnabled(False)

			elif isinstance(widget, QtGui.QComboBox):
				widget._QCombo_setMultiValue(widget, True)
			else:
				LOG.warn('multiple_values: %s/%s' % (name, widget))
##		else:
##			if isinstance(widget, QtGui.QComboBox):
##				widget._QCombo_setMultiValue(widget, False)
##
##			if isinstance(widget, QtGui.QCheckBox):
##				widget.setTristate(False)
##				widget.setText(widget.text().split(' (multiple values)')[0])
##				#widget.setStyleSheet('')
##				widget.setChecked(value or False)
##				widget.setEnabled(True)
##
##			elif isinstance(widget, QtGui.QDateEdit):
##				# and rows[0][name] is None:
##				return
##			qth.setValue(widget, rows[0][name])

	if not multiple_values:
		# single value
		widget.setStyleSheet('')

		if name=='year': # project hack
			value = str(value)

		if isinstance(widget, QtGui.QComboBox):
			if value is None:
				value = '' # set to empty (first) combo item
			if isinstance(value, (int, long)):
				value = str(value)
			qth.setValue(widget, value, True)#._QCombo_setMultiValue(widget, False)
			widget.blockSignals(blockSignals)

			# remove 'multiple values' entry frtom combo if it has been set
			# THIS DOESNT WORK!
			items = [widget.itemText(i) for i in range2(widget.count())]
			if 'multiple values' in items:
				widget.removeItem(widget.count()-1)

		elif is_spinBox(widget) and value is None:
			qth.setValue(widget, -1, True)

		elif isinstance(widget, QtGui.QDateEdit)\
		     and value is None:
			widget.setDate(QtCore.QDate.currentDate())

		elif isinstance(widget, QtGui.QCheckBox):
			widget.setTristate(False)
			widget.setText(widget.text().split(' (multiple values)')[0])
			#widget.setStyleSheet('')
			widget.setChecked(value or False)
			widget.setEnabled(True)

		else:
			# JAJAJAJAJ
			if name == 'tags' and isinstance(value, list):
				value = ', '.join(value)
			elif name == 'year' and isinstance(value, (int,long)):
				value = str(value)
			qth.setValue(widget, value, True)

		widget.blockSignals(False)


def set_multi_enable_state(self):
	LOG.debug('')
	for w in self.single_save_widgets:
		w.setDisabled(self.multi_selected)


def is_enabled(widget):
	#LOG.debug('')
	if isinstance(widget, (QtGui.QLineEdit, QtGui.QComboBox)):
		return widget.isEnabled()
	return widget.isEnabled()


def clear(self):
	LOG.debug('')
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


def __get_values(self):
	LOG.debug('')
	values = {}
	fields = self.widgets()
##	fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
##                  if name.startswith('f_'))
##	radiobuttons = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
##                  if name.startswith('rb_'))

	for name, widget in fields.items():
		if is_enabled(widget):
			values[name] = qth.getValue(widget)

	if self.page_type=='Project':
		if not self.gui.start_date_enable.checkState() and 'start_date' in values:
			del(values['start_date'])

		if not self.gui.due_date_enable.checkState() and 'due_date' in values:
			del(values['due_date'])

		if values['year'] not in (None, 'None', '', 'multiple values'):
			values['year'] = int(values['year'])

	cleaned = {}
	for k, v in values.items():
		if v=='multiple values':
			continue

		if isinstance(fields[k], QtGui.QCheckBox)\
			and 'multiple values' in fields[k].text():
			continue

		if self.initial_values and self.initial_values[0].get(k) == v:
			continue

		if v==-1:
			v = None # no_value break
		elif v == '':
			v = None

		cleaned[k] = v

	if self.page_type=='Project' and 'fps' in cleaned:
		cleaned['fps'] = int(cleaned['fps'])

	cleaned['id'] = qth.getValue(self.gui.f_id) # use current entity
	return cleaned


def get_values(self):
	values = {}
	fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
                  if name.startswith('f_'))
	fields2 = self.widgets()
	for name, widget in fields.items():
		if is_enabled(widget):
			values[name] = qth.getValue(widget)

	if hasattr(self.gui, 'start_date_enable'):
		if not self.gui.start_date_enable.checkState() and 'start_date' in values:
			del(values['start_date'])
		if not self.gui.due_date_enable.checkState() and 'due_date' in values:
			del(values['due_date'])

	if values['year']:
		try:
			values['year'] = int(values['year'])
		except:
			pass # multiple values

	cleaned = {}
	for k, v in values.items():
		if v=='multiple values':
			continue

		if self.initial_values and self.initial_values[0].get(k) == v:
			continue

		if v in (-1, '', qshot._NO_VALUE):
			v = None

		cleaned[k] = v

	if cleaned.get('fps'):
		cleaned['fps'] = int(cleaned['fps'])

	cleaned['id'] = qth.getValue(self.gui.f_id)
	return cleaned


def create(self, values):
	LOG.debug('')
	if not values.get('code') and not values.get('name'):
		QtGui.QMessageBox.information(self,
	                    'Error', 'Name and/or Code not set',
	                    QtGui.QMessageBox.Ok)
		return

	if self.page_type=='Project':
		# Just set code to same as name
		if not values['name']:
			import qshot.lib.helpers as h
			values['name'] = values['code']#h.str_safe(values['name'])
			qth.setValue(self.gui.f_name, values['name'])
		if not values['code']:
			import qshot.lib.helpers as h
			values['code'] = h.str_safe(values['name']).lower()
			qth.setValue(self.gui.f_code, values['code'])

	DIE = False # debug
	if DIE: # DIE = True
		return

	values = dict((k,v) for k,v in values.items() if v not in (None,''))
	if 'code' not in values:
		import qshot.lib.helpers as h
		values['code'] = h.str_safe(values['name'], scandinavian=True).lower()

	showed_error = None
	def error_callback(message):
		showed_error = message
		QtGui.QMessageBox.critical(self, 'Error', message)

	from qshot.api import create
	projectrecord = create._create_entity(entity_type='Project',
										  assert_unique = True,
										  add_to_session = True,
										  commit = True,
										  return_type = 'record',
										  validate_columns_exist = False,
										  debug = None,
										  error_callback = error_callback,
										  **values)
	if not projectrecord:
		if showed_error:
			# Something failed during project creation, but an error message
			# has already been displayed to the user, so just abort
			return
		else:
			raise RuntimeError('Shit got sick while creating project')

##	import qshot.sql.model as m
##	projectnames = m.Project.find(m.Project.code==values['code'])
##	if projectnames:
##		QtGui.QMessageBox.warning(self,
##	                    'Duplicate name', "A project with the code '%s' already exists. Please choose something else" % values['code'],
##	                    QtGui.QMessageBox.Ok)
##		return
##
##	ENTITY = m.Project(**values)
##
##	for key, value in values.items():
##		if getattr(ENTITY, key, None) != value:
##			LOG.critical('Possibly not saved: %s (%s)' % (key,value))
##
##	ENTITY.add_to_session(True)

	self.gui.f_id.setText(str(projectrecord.id))

	self.dirty = False
	self.initial_values = [projectrecord.extract()]
	return self.initial_values


def save(self, values):
	try:
		LOG.debug(unicode(values))
	except:
		LOG.debug('')
	db_ids = values.pop('id')
	if not db_ids:
		new_projects = create(self, values)
		if not new_projects:
			return
		assert isinstance(new_projects, list)
		#self._sig_detailpage_save_new.emit(new_projects)
		return new_projects
	else:
		db_ids = map2(int, db_ids.split(','))

	if not hasattr(self, '_table'):
		LOG.critical("self._table.query() ERROR")
		import qshot.sql.model as m
		self._table = m.Project

	entities = self._table.query().filter(self._table.id.in_(db_ids)).all()

	changed = []
	result_text = []

	for ENTITY in entities:
		for k, v in values.items():
			if not hasattr(ENTITY, k):
				#print 'no attr on project:',k
				continue
			original_value = getattr(ENTITY, k, None)

			if v==-1:
				v = None # no_value break
			if v in ('',None) and original_value in ('',None):
				continue
			elif v != original_value:
				name = ENTITY.name or ENTITY.code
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

				setattr(ENTITY, k, v)
				changed.append((ENTITY.ID, k, v))
##				if k == 'path_root':
##					# model automatically modifies these columns when path_root is changed:
##					changed.append((ENTITY.ID, 'path_movie', ENTITY.path_movie))
##					changed.append((ENTITY.ID, 'path_offline', ENTITY.path_offline))
##					changed.append((ENTITY.ID, 'path_online', ENTITY.path_online))

	if not changed:
		show_message(self.gui.scrollAreaWidgetContents_2,
		             ['No changes to save'], 1000)
		return
	else:
		ENTITY.session.commit()

	if len(result_text)>10:
		result_text_length = len(result_text)
		if result_text_length>10:
			result_text = result_text[:10]
		result_text.append('%i more...'%(result_text_length-10))
		result_text.insert(0, 'Saved %i values'%result_text_length)
	try:
		self.appx.gui.showPopupThing(result_text, 2000)
	except:
		pass
	self.set_dirty(False, 'save done')

	return changed


def show_message(widget, lines, timeout=2000):
	LOG.debug('')
	from qshot.qt.gpl.message import PopupMessageWidget
	popup = PopupMessageWidget(widget)
	popup.showMessage('<br>'.join(lines), timeout=timeout)
	popup.updatePosition(QtCore.QPoint((widget.x()+20),10))
	return popup

def set_webview(self, rows, parent_widget):
	if hasattr(self.gui, 'mainFrame_right'):
		parent_widget = self.gui.mainFrame_right
		rect = parent_widget.visibleRegion().boundingRect()
		parent_w, parent_h = rect.width(), rect.height()
		# kattemann:
		# ghhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhyyyyytgvbfc_widget.visibleRegion()
