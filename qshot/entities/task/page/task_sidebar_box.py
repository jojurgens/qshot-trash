import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.sql.model as m
import qshot._config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.icons2 as qicons
from qshot.entities.task.page import kUSERS, kPROJECTS, HIDE_STEPS, NOT_WORK_STATUSES
import qshot.entities.task.page.task_sidebar_scratch as task_sidebar_scratch

import qshot.api.cache as api_cache
PROJECTCACHE = api_cache.ProjectCache()

import qshot.loggers
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)


class TaskFilterBox(QtGui.QFrame):
	#signal_filterBoxNEW_changed = QtCore.pyqtSignal(str)
	#signal_filterBoxNEW__isDirty = QtCore.pyqtSignal(bool)
	signal_boxfilters2_changed = QtCore.pyqtSignal(str)
	signal_box_is_dirty = QtCore.pyqtSignal(bool)

	__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskFilterBox').debug


	_columns = [{
		        'code': 'id',
		        'name': 'id',
		        'datatype': 'int',
		        'hidden': True
		    },{
		        'code': 'icon',
		        'datatype': 'icon',
		        'width': 20
		    },{
		        'code': 'code',
		        'width': 180,
		        'hidden': True
		    },{
		        'code': 'name',
		        'width': 120
		    },{
		        'code': 'weight',
		        'datatype': 'int',
		        'width': 22,
		        'hidden': True
		    },{
		        'code': 'count',
		        'datatype': 'int',
		        'width': 22
		    }]


	def __init__(self, parent, what, lazy=False, height=None, _debug_printing=False,
	             values=None, show_count=False, ):
		super(TaskFilterBox, self).__init__(parent)

		assert isinstance(parent, QtGui.QWidget)
		assert isinstance(what, basestring)
		self.DICT = self.__dict__
		self.what = what
		self._debug_printing = _debug_printing

		assert isinstance(what, basestring)
		self.values = values
		self.dirty = False
		self.what = what
		self.show_count = show_count

		if height:
			self.setMinimumHeight(height)
			self.setMaximumHeight(height)

		if not lazy:
			self.build()


##	def build(self):
##		#super(FilterBox, self).build()
##		#self.grid = FAEN_I_HELVETE(self.values)
##		self.listWidget = ListWidget(self, self.what, self.values, show_count=self.show_count)
##		self.listWidget.signal_selection_changed.connect(
##		    lambda: self.signal_boxfilters_changed.emit())
##
##		self.mainLayout.addWidget(self.listWidget)
##		self.mainLayout.setContentsMargins(5,15,5,5)



	def build(self):
		self.mainLayout = QtGui.QVBoxLayout(self)
		#self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(5,10,5,10) # ltrb

		from qshot.qgrid.controller import Controller
		self.grid = Controller(self,
		                       name = 'asdfasf',
		                       app_id_REFACTOR_2015 = ['asdas', 'asd'],
		                       columnConfig = self._columns,
		                       showGridLines = False,
		                       prettyBlue = True,
		                       #minimumRowHeight = 18,
		                       #maximumRowHeight = 18,
		                       alternatingRowColors = False)

		self.grid.VIEW.header().hide()
		self.grid.VIEW.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

		if CONFIG.EMIT_DATA:
			self.grid.signal_afterSelectionChanged_DATA.connect(
				lambda *x: self.signal_boxfilters2_changed.emit(self.what))
			self.grid.signal_afterSelectionChanged_DATA.connect(self.set_box_dirty)
		elif CONFIG.EMIT_INDEXES:
			self.grid.signal_afterSelectionChanged_INDEXES.connect(
			    lambda *x: self.signal_boxfilters2_changed.emit(self.what))
			self.grid.signal_afterSelectionChanged_INDEXES.connect(self.set_box_dirty)
		elif CONFIG.EMIT_VIEW:
			self.grid.signal_afterSelectionChanged_VIEW.connect(
			    lambda *x: self.signal_boxfilters2_changed.emit(self.what))
			self.grid.signal_afterSelectionChanged_VIEW.connect(self.set_box_dirty)

		self.mainLayout.addWidget(self.grid.VIEW)
		self.mainLayout.setContentsMargins(5,15,5,5)

		CONFIG._set_tooltip(self, '1736a - sidebar.TaskFilterBox')
		CONFIG._set_tooltip(self.grid.VIEW, '1736b - sidebar.TaskFilterBox.grid')


	def load(self, gui_values):
		"""If any rows are currently selected, make sure that theyre still shown
		after applying filters, even if no matches"""
		self.__debug('')
		current_selection = self.get_selected()
		if len(current_selection)>2:
			self.get_selected_text()

		if CONFIG.debug['reload_task_sidebar_queries']:
			reload(task_sidebar_scratch)

		self.querybuilder = BuildBoxQuery(self.what,
		                                  parent_sidebar = self.parent(),
		                                  parent_box = self,
		                                  _debug_printing = self._debug_printing)
		self.records = self.querybuilder.FIND(gui_values)

		records_by_id = dict((x['id'], x) for x in self.records)
		self.previous_selection_by_id = dict((x.sourcedata['id'], x.sourcedata) \
		                                     for x in current_selection)

		for x in self.previous_selection_by_id:
			if x not in records_by_id:
				x = self.previous_selection_by_id[x]
				if self.what=='status2':
					x['code'] = x['code'].split('-')[1]
				x['count'] = 0
				self.records.append(x)

		self._load_data_in_grid()

##		q = self.querybuilder.query_new
##		if CONFIG.debug['show_request_as_tooltip']:
##			self.setToolTip(u'%s\n%s' % (q.time,q.print_(print_=False)))


	def _load_data_in_grid(self):
		self.__debug('')
		[x['code'] for x in self.records]
		self.grid.updateView(self.records)
		if self.previous_selection_by_id:
			self.select_rows(self.previous_selection_by_id) # infinite task loop here?


	def get_selected(self): # move to daddy
		self.__debug('')
		return self.grid.VIEW.getSelected()


	def get_selected_text(self): # move to daddy
		"""Return list of ``code`` value for each selected item. If code is 'none', returns ''"""
		self.__debug('')
		text = []
		#if not hasattr(
		for row in self.grid.VIEW.getSelected(): # len(self.grid.VIEW.getSelected())
			data = row.sourcedata
			#assert all([x.isalpha() for x in data['id']])# temp sort by code hack
			if data['code'] == 'none':
				text.append('')
			else:
				text.append(data['code'])

		return text


	def clear_selection(self, blockSignals=False):
		self.__debug('')
		self.grid.VIEW.clearSelection(blockSignals=blockSignals)
		self.set_box_dirty(None, None, [])


	def select_rows(self, ids, shitfuckbangbanana='debug'):
		self.__debug('maintain selection: %s' % ids)

		indexes = []
		view = self.grid.VIEW
		indexes = view.getIndexes()
##		if all([isinstance(id, (int,long)) for id in ids]):
##			codes = [x.internalPointer().get('id')['value'] for x in indexes]
##		else:
##			codes = [x.internalPointer().get('id')['value'] for x in indexes]
		select_indexes = []

		key = 'id'
		if all([isinstance(id, basestring) for id in ids]):
			key = 'code'

		for index in indexes:
			item = index.internalPointer()
			id = item.get(key)['value']
			if isinstance(id, basestring) and 'SORTHACK' in id:
				id = id.split('-')[-1]
			if id in ids:
				select_indexes.append(index)

		#if shitfuckbangbanana=='step_shot':
			#print '@sdsd', select_indexes
		#else:
			#return
		view.selectRows(select_indexes, blockSignals=CONFIG.INFINITE_TASK_LOAD_FIX)


	def set_box_dirty(self, x=None, y=None, selection=None):
		self.__debug('')
		if selection is not None:
			self.dirty = len(selection)>0
		else:
			self.dirty = len(self.grid.VIEW.selectedIndexes())>0
		self.__debug('%s dirty = %s' % (self.__class__.__name__, self.dirty))
		self.signal_box_is_dirty.emit(self.dirty)


	def set_height(self):
		self.__debug('')
		row_height = 21
		box_chrome = 25
		if self.what=='status2':
			box_chrome = 50
		grid_height = (len(self.records)*row_height)
		if grid_height < 20:
			grid_height = 20
		if grid_height > 220:
			grid_height = 220

		self.hide()
		self.setMinimumHeight(grid_height+box_chrome)
		self.setMaximumHeight(grid_height+box_chrome)
		self.show()
		self.setToolTip('TaskFilterBox (%i*%i)+%i = %i' \
		                % (row_height, len(self.records), box_chrome, grid_height+box_chrome))


class BuildBoxQuery(object):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.BuildBoxQuery').debug

	def __init__(self, what, parent_sidebar, parent_box, _debug_printing=False):#, projectnames):
		self.__debug('')
		self.what = what.replace('2','')
		self.parent_sidebar = parent_sidebar
		self.parent_box = parent_box
		self._debug_printing = _debug_printing


	def FIND(self, gui_values):
		self.__debug('');
		_WHAT = self.what
		gui_values = gui_values.copy()
		gui_values.pop(self.what,'')

		self.filters = get_filters('BuildBoxQuery (%s)'%self.what,
		                           self.parent_box, **gui_values)

		if self.what=='status':
			columns = [m.func.count(m.Task.status), m.Task.status]
			group_by = m.Task.status
		elif self.what==kUSERS:
			columns = [m.func.count(m.Task.usernames), m.Task.usernames]
			group_by = m.Task.usernames
		elif self.what in (kPROJECTS, 'project'):
			columns = [m.func.count(m.Task.projectname), m.Task.projectname]
			group_by = m.Task.projectname
		elif self.what.startswith('step'):
			columns = [m.func.count(m.Task.step), m.Task.step]
			group_by = m.Task.step
			if self.what == 'step_asset':
				self.filters['conditions']['conditions'].append(
				    ['link_type', 'is', 'Asset'])
			else:
				self.filters['conditions']['conditions'].append(
				    ['link_type', 'is', 'Shot'])

		import qshot.api.find as api_find

		args = dict(conditions = self.filters['conditions'],
		            columns = columns,
		            group_by = group_by,
		            dates = self.filters.get('dates'),
		            text_search = self.filters['text_search'])
		# this included exclude_omitted = False
		# why would we do that?

		query_result = api_find.fancyfind('Task', **args)

		if self._debug_printing:
			query_result.print_query()

		self.records = query_result.execute()
		result = self._cleanup_results(self.records)

		import os, pprint
		if os.getenv('USERNAME') in ('jo','joju'):
			import pprint
			import qshot.sql.helpers as sqh
			tip = ('<pre>%s\n\n%s</pre>' \
			       % (query_result._querystring,
			          pprint.pformat(self.filters['conditions'])))
			self.parent_box.setToolTip(tip)
			self.parent_box.grid.VIEW.setToolTip(tip)

		return result


	def _cleanup_results(self, records):
		self.__debug('')
		entries = []
		nada = 0
		#if not RAW_TASK_QUERY:
		for rec in records:
			if 'count_1' in rec:
				rec['count'] = int(rec.pop('count_1'))
			for k,v in rec.items():
				if k.startswith('count(Task.'):
					rec['count'] = rec.pop(k)
				elif k.startswith('Task.'):
					rec[k.split('.')[1]] = rec.pop(k)

		if self.what=='users':
			records = sorted(records, key=lambda x: x['usernames'])

		for i, r in enumerate(records):
			if self.what=='status':
				nada, entries = self._entry_status(i, r, nada, entries)
			elif self.what=='users':
				nada, entries = self._entry_user(i, r, nada, entries)
			elif self.what=='project':
				nada, entries = self._entry_project(i, r, nada, entries)
			elif self.what.startswith('step'):
				nada, entries = self._entry_step(i, r, nada, entries)

		if nada:
			self._add_none(entries, nada)

		entries = sorted(entries, key=lambda x: x['weight'])
		return entries


	def _entry_status(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self.__debug('')
		if record['status'] in (None, '', '-1'):
			nada += record['count']
		else:
			if record['status'] not in config_tasks.STATUSES:
				print 'MEGA ERROR: Unknown Task status: %s' % record['status']
				return nada, entries
			status = config_tasks.STATUSES[record['status']]

			entries.append({
		        'id': status.code, # silly, this was probably used by some sort hack. SHou ld just be same as weight
		        'code': status.code,
		        'name': status.name,
		        'icon': status.icon,
		        'weight': status.weight,
		        'count': int(record['count'])
		    })
		return nada, entries


	def _entry_step(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self.__debug('')
		if record['step'] in (None, '', '-1'):
			nada += record['count']
		else:
			step_code = record['step']
			entity_type = self.what.split('_')[1].capitalize()
			step = config_tasks.STEPS3[entity_type].get(step_code, {})

			if not step:
				entries.append({
				    'id': 0,
				    'code': step_code, # cheap sort hack
				    'name': step_code,
				    'weight': 0,
				    'count': int(record['count'])
				})
			else:
				entries.append({
					'id': step.id,
					'code': step.code, # cheap sort hack
					'name': step.name,
					'icon': step.icon,
					'weight': step.weight,
					'count': int(record['count'])
				})
		return nada, entries


	def _entry_user(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self.__debug('')
		ent = record['usernames']
		if ent in (None, '', '-1'):
			nada += record['count']
		else:
			entries.append({
		        'id': ent,
		        'code': ent,
		        'name': ent,
		        'icon': qicons.qshot.User,
		        'weight': i,
		        'count': int(record['count'])
		    })
		return nada, entries


	def _entry_project(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self.__debug('')
		prj = PROJECTCACHE.get(record['projectname'])
		if prj:
			entries.append({
		        'id': prj['id'],
		        'code': prj['code'],
		        'name': prj['name'],
		        'icon': qicons.getProjectIcon('project_type', prj['project_type']),
		        'weight': i,
		        'count': int(record['count'])
		    })
		return nada, entries


	def _add_none(self, entries, count):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self.__debug('')
		entries.append({
	        'id': 'none',
	        'code': 'none',
	        'name': '(none)',
	        'icon': None,
	        'weight': -1,
	        'count': count
	    })




def restrict_to_active_projects():
	projects = [p['code'] for p in PROJECTCACHE.get_active_projects_with_tasks()]
	return projects


def get_gui_values(self):
	#DEBUG('')
	users      = self.boxes[kUSERS].get_selected_text()
	status     = self.boxes['status2'].get_selected_text()
	status = [st.split('-')[-1] for st in status]
	step_asset = [x.sourcedata['code']
	              for x in self.boxes['step_asset'].get_selected()]
	step_shot = [x.sourcedata['code']
	              for x in self.boxes['step_shot'].get_selected()]
	projects   = [x.sourcedata['code']
	              for x in self.boxes['project2'].get_selected()]
	my_tasks_only = self.show_what.show_my_tasks.isChecked()

	default_projects = projects == []
	if not projects:
		# If no projects are selected and Show My Tasks only is set, just pass
		# whichever project are showing in the ProjectBox list, since they've been
		# filtered by value already.
		# If showing all tasks, filter by active projects
		if my_tasks_only:
			projects = [x['code'] for x in self.boxes['project2'].grid.sourceData()]
		else:
			projects = restrict_to_active_projects()
	dates      = self.boxes['date'].get_filters('get_gui_values')
	#my_tasks   = self.show_my_tasks.isChecked()

	result = {kPROJECTS: projects,
	          'default_projects': default_projects,
	          kUSERS: users,
	          'status': status,
	          'text_search': '',
	          'step_shot': step_shot,
	          'step_asset': step_asset,
	          'dates': dates,
	          'my_tasks': my_tasks_only,
	          'work_only': self.boxes['status2'].work_only.isChecked(),
	          'asset_only': self.show_what.show_asset.isChecked(),
	          'shot_only': self.show_what.show_shot.isChecked(),
	          }
	if hasattr(self, 'SEARCH_FIELD_UGLY_HACK'):
		# initial call to this method happens BEFORE search field is added
		result['text_search'] = self.SEARCH_FIELD_UGLY_HACK.text()
	return result


def get_filters(self, called_from, **gui_values):
	#DEBUG('')

	if not gui_values:
		gui_values = get_gui_values(self)
	f = gui_values.copy()
	f[kPROJECTS]     = gui_values.get(kPROJECTS)
	f['status']      = gui_values.get('status')
	f['shot_steps']  = gui_values.get('step_shot')
	f['asset_steps'] = gui_values.get('step_asset')
	f['work_only']   = gui_values.get('work_only')
	f['dates']       = gui_values.get('dates')
	f['text_search'] = gui_values.get('text_search')
	f['users']       = gui_values.get(kUSERS)
	f['my_tasks']    = gui_values.get('my_tasks')

	has_filters = False
	conditions = {'operator': 'and', 'conditions': []}

	if f[kPROJECTS]:
		conditions['conditions'].append(['projectname', 'is', f[kPROJECTS]])
		has_filters = True

	if f['status']:
		conditions['conditions'].append(['status', 'is', f['status']])
		has_filters = True
	elif f['work_only']: # and not status dirty?
		conditions['conditions'].append(
		    ['status', 'is_not', NOT_WORK_STATUSES])
		has_filters = True

	#------------------------------
	if f['shot_steps'] and not gui_values['asset_only']:
		conditions['conditions'].append({
		   'conditions': [['step', 'is', f['shot_steps']],
		                  ['link_type', 'is', 'Shot']],
		   'operator': 'and'})
		has_filters = True

	if f['asset_steps'] and not gui_values['shot_only']:# and len(f['asset_steps']) != len(self.steps['Asset']):#len(self.boxes['shot_steps'].listWidget.children()):
		conditions['conditions'].append({
		   'conditions': [['step', 'is', f['asset_steps']],
		                  ['link_type', 'is', 'Asset']],
		   'operator': 'and'})
		has_filters = True
	#------------------------------

	# Restrict what entity types to show.
	# Note: when radioBoxes are set to All, that currently means all Asset and
	# Shot tasks, NOT Sequence. If we were to have projects with REAL sequence tasks,
	# that won't work. Fix Fix Fix #49848
	if gui_values['asset_only']:
		conditions['conditions'].append(['link_type', 'is', 'Asset'])
	elif gui_values['shot_only']:
		conditions['conditions'].append(['link_type', 'is', 'Shot'])
	else:
		conditions['conditions'].append(['link_type', 'is', ['Asset', 'Shot']])

	if f['my_tasks']:
		conditions['conditions'].append(['usernames', 'is', [qshot.LoggedInUser.name]])
		f[kUSERS] = [qshot.LoggedInUser.name]
		has_filters = True
	elif f['users']:
		conditions['conditions'].append(['usernames', 'is', f['users']])
		has_filters = True

	# solan hack
	conditions['conditions'].append(['step', 'is_not', HIDE_STEPS])

	if conditions:
		f['conditions'] = conditions

	#f['text_search'] = f['text_search']
	#DEBUG('get_filters done')
	return f