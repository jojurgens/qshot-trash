from qshot.qt import QtGui, QtCore, Qt

import qshot.qgrid.delegates
from qshot.qt.color import Color2
from qshot.qgrid.config import colors as COLORS


def set_values(self, rows):
	self.setting_initial_values = True
	if not rows:
		self
	ent = rows[0]
	if ent.get('cut_duration'):# is not None and ent['cut_out'] is not None:
		self.gui.label_length.show()
		self.gui.label_length.setText(
		    '{cut_duration} frames / {seconds}'.format(**ent))
	else:
		self.gui.label_length.hide()

	set_labels(self, ent)

	if hasattr(self.gui, 'rb_int_ext__ext'):
		if ent['int_ext']=='int':
			self.gui.rb_int_ext__int.setChecked(True)
		elif ent['int_ext']=='ext':
			self.gui.rb_int_ext__ext.setChecked(True)
		elif ent['int_ext']=='both':
			self.gui.rb_int_ext__both.setChecked(True)
		else:
			self.gui.rb_int_ext__int.setChecked(False)
			self.gui.rb_int_ext__ext.setChecked(False)
			self.gui.rb_int_ext__both.setChecked(False)
##
##	if self.projectname=='solan':
##		__solan_1_hack(ent, self)


	if hasattr(self, 'GRID') and not self._standalone:
		main_grid_data = [x['id'] for x in self.DADDY.GRID.CONTROLLER.sourceData()]
		this_grid_data = [x['id'] for x in self.GRID.CONTROLLER.sourceData()]
		if main_grid_data != this_grid_data:
			self.GRID.CONTROLLER.updateView(self.DADDY.GRID.CONTROLLER.sourceData())

		views = self.GRID.views()
		views.setLayout('boxView')

		#self.GRID.CONTROLLER.clearSelection()

		#self.GRID.select_rows_by_id([ent['id']], emit_selection_changed=False)
		view = self.GRID.views().boxView
		for index in view.getRows(indexes=True):
			item = index.internalPointer()
			id = item.get('id')['value']
			if id == ent['id']:
				#view.selectRows([index], blockSignals=True)
				view.setCurrentIndex(index)
				view.visualRect(index).y()
				#if index not in view.getVisibleRows():
				#view.setVerticalScrollMode(QtGui.QAbstractItemView.ScrollPerPixel)
				view.setAutoScroll(True)
				view.scrollTo(index, QtGui.QAbstractItemView.EnsureVisible)


	self.setting_initial_values = False

##def __solan_1_hack(ent, self):
##	import qshot.sql.helpers as sqh
##	notes_query = ('SELECT Note.id, Note.subject, Note.content , Note.step '
##		           'FROM `x_Note_Shot`, `Note` '
##		           'WHERE x_Note_Shot.Shot_id=%i '
##		           'AND Note.type="sticky" '
##		           'AND Note.id = x_Note_Shot.Note_id') % ent['id']
##	notes = sqh.execute(notes_query)
##	notes = dict((n['step'], n) for n in notes)
##
##	for objectName, widget in self.gui.__dict__.items():
##		if objectName.startswith('f_notes'):
##			widget.blockSignals(True)
##			widget.setPlainText('')
##
##	none_task_sticky =  []
##	for step, note in notes.items():
##		if note['subject']=='Take Notes':
##			self.gui.f_notes_take.setPlainText(note['content'])
##			continue
##		if step is None:
##			none_task_sticky.append(note)
##			continue
##		field = getattr(self.gui, 'f_notes_'+step, None)
##		text = ''
##		if field:
##			if note['subject'] and note['content']:
##	##				if note['subject'] == step.capitalize()\
##	##				   or not['
##	##				   or note['subject'] == step.capitalize()+' Sticky':
##				text = note['content']
##				#else:
##				#	text = '%s\n%s' % (note['subject'], note['content'])
##			elif note['subject']:
##				text = note['subject']
##			elif note['content']:
##				text = note['content']
##			field.setPlainText(text)
##
##	if len(none_task_sticky)==1:
##		self.gui.f_notes_other.setPlainText(none_task_sticky[0]['content'])
##
##
##	for objectName, widget in self.gui.__dict__.items():
##		if objectName.startswith('f_notes'):
##			widget.blockSignals(False)


def set_labels(self, ent):
	if hasattr(self.gui, 'label_animator'):
		tasks = dict((t['step'], t) for t in ent['tasks'])

		if hasattr(self.gui, 'label_title'):
			self.gui.label_title.setText(str(ent['title']))

##		animator = tasks.get('anim',{}).get('usernames', 'Unknown')
##		self.gui.label_animator.setText('<b>Animator:</b> ' + animator)



		if 'anim' in tasks:
			anim = tasks.get('anim',{}).get('usernames')
			anim = anim or 'Unknown'
			self.gui.label_animator.setText('<b>Animator:</b> ' + anim)
		else:
			self.gui.label_animator.setText('')

		if 'light' in tasks:
			light = tasks.get('light',{}).get('usernames')
			light = light or 'Unknown'
			self.gui.label_light.setText('<b>Light:</b> ' + light)
		else:
			self.gui.label_light.setText('')

		if 'comp' in tasks:
			comp = tasks.get('comp',{}).get('usernames')
			comp = comp or 'Unknown'
			self.gui.label_comp.setText('<b>Comp:</b> ' + comp)
		else:
			self.gui.label_comp.setText('')