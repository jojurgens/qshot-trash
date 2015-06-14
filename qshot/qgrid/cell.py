import qshot.qgrid.data


class HideZeroCell(qshot.qgrid.data.Cell):
	"""Dont't display anything if value is zero or less"""
	_lazy = True
	def set_data(self):
		tm = time.time()
		self.value = self._rowSourceData.get(self._columnConfig.code)
		self.value_sort = str(self.value)
		if self.value in (666, -1, 0, '', None):
			self.value_display = ''
			self.value_grouping = 'None'
		else:
			self.value_display = self.value_grouping = str(self.value)
		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data




class DateCell(qshot.qgrid.data.Cell):
	_icons = qshot.config_tasks.STATUSES._icons
	_lazy = True

	def set_data(self):
		tm = time.time()
		self.value = self._rowSourceData.get(self._columnConfig.code)
		if self.value:
			datestr = self.value.strftime('%d %B')
			self.value_display = datestr
		else:
			self.value_display = ''

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data



##class TaskDateCell(qshot.qgrid.data.Cell):
##	_lazy = True
##
##	def set_data(self):
##		tm = time.time()
##
##		self.value = self._rowSourceData.get(self._columnConfig.code)
##		self.value_sort = str(self.value)
##		self.value_display, icon = pretty_date(self.value)
##		self.value_grouping = self.value_display.split('\n')[0]
##		if icon:
##			self.pixmap = icon.getQPixmap()
##
##		self._time = time.time()-tm
##		return self.value_display
##	setGridDatax = set_data
##
##class TaskDateCell2(qshot.qgrid.data.Cell):
##	_lazy = True
##
##	def set_data(self):
##		tm = time.time()
##
##		self.value = self._rowSourceData.get(self._columnConfig.code)
##		self.value_sort = str(self.value)
##		if self.value:
##			self.value_display = '%s\n%s' % (self.value.strftime('%b %d'), pretty_date2(self.value))
##			self.value_grouping = str(self.value.date())
##
####			if self.value.date() == dt.datetime.today().date():
####				self.pixmap = qicons.icons.calendar12.getQPixmap()
####			elif self.value.date() < dt.datetime.today().date():
####				self.pixmap = qicons.arrow.thin_left_8.getQPixmap()
####			else:
####				self.pixmap = qicons.arrow.thin_right_8.getQPixmap()
##		else:
##			self.value_display = ''
##			self.value_grouping
####			self.pixmap = None
##
##
##		self._time = time.time()-tm
##		return self.value_display
##	setGridDatax = set_data
##
##def pretty_date(date, date_format='%B %d'):
##	if not date:
##		return '', None
##	# TASK DATETIME SCHEMA
##	try:
##		date_display = '%s\n%s' %\
##			    (date.strftime(date_format), timedate.pretty_day(date))
##		if date == dt.date.today():
##			icon = qicons.icons.calendar12
##		elif date < dt.date.today():
##			icon = qicons.arrow.thin_left_8
##		elif date:
##			icon = qicons.arrow.thin_right_8
##	except:
##		date_display = '%s\n%s' %\
##			    (date.strftime(date_format), timedate.pretty_day(date))
##		if date == dt.datetime.today():
##			icon = qicons.icons.calendar12
##		elif date < dt.datetime.today():
##			icon = qicons.arrow.thin_left_8
##		elif date:
##			icon = qicons.arrow.thin_right_8
##
##	return date_display, icon
##
##def pretty_date2(date, date_format='%b %d'):
##	if not date:
##		return ''
##	pretty = ''
##	datestr = date.strftime('%b %d')
##	if date.date() == dt.datetime.now().date(): # ha ha cheap
##		return 'Today'
##	elif date.date() == date.today() - dt.timedelta(1):
##		return 'Yesterday'
##	elif date.date() == date.today() + dt.timedelta(1):
##		return 'Tomorrow'
##	if timedate.is_this_week(date):
##		return date.strftime('%A')
##	elif timedate.is_last_week(date):
##		return date.strftime('%A') + ' previous week'
##	elif timedate.is_next_week(date):
##		return date.strftime('%A') + ' next week'
##	else:
##		return timedate.time_ago(date, h=False)
##
##	# TASK DATETIME SCHEMA
####	try:
##	pretty = timedate.pretty_day(date)
##	date_display = '%s\n%s' %\
##            (date.strftime('%a, %b %d'), timedate.pretty_day(date))
####		if date == dt.date.today():
####			icon = qicons.icons.calendar12
####		elif date < dt.date.today():
####			icon = qicons.arrow.thin_left_8
####		elif date:
####			icon = qicons.arrow.thin_right_8
####	except:
####		date_display = '%s\n%s' %\
####			    (date.strftime(date_format), timedate.pretty_day(date))
####		if date == dt.datetime.today():
####			icon = qicons.icons.calendar12
####		elif date < dt.datetime.today():
####			icon = qicons.arrow.thin_left_8
####		elif date:
####			icon = qicons.arrow.thin_right_8
##
##	return date_display
##
##
##def is_this_week(date):
##	if not date:
##		return False
##	try:
##		return date >= THIS_WEEK[0] and date <= THIS_WEEK[1]
##	except:
##		# TASK DATETIME SCHEMA
##		return (date >= dt.datetime.combine(THIS_WEEK[0], dt.datetime.min.time())\
##		       and date <= dt.datetime.combine(THIS_WEEK[1], dt.datetime.min.time()))
##"""
##hege says ALWAYS SHOW
##
##Always show task dates (hege request)
##def show_dates(status, start_date, due_date):
##	'''Returns True task is in progress OR given start and/or due dates are
##	no later than the week after the current one.'''
##	if status in ('ip','rev','apr'):
##		return True
##	elif status=='fin':
##		return False
##	else:
##		if (start_date, due_date) == (None, None):
##			return False
##		elif start_date is None:
##			return due_date <= NEXT_WEEK[1]
##		elif due_date is None:
##			start_date <= NEXT_WEEK[1]
##		else:
##			return start_date <= NEXT_WEEK[1] or due_date <= NEXT_WEEK[1]
##"""
### hege says ALWAYS SHOW
##def show_dates(status, start_date, due_date): # Qvisten/Qshot
##	if status in (None, '', 'ip','rev','apr'):
##		return 1
##	elif status in 'fin':
##		return 0
##	else:
##		if (start_date, due_date) == (None, None):
##			return 0
##		return 1
##
##def _build_datewidget(self):
##	from qshot.entities.task.page.task_menu import Ui_Form
##
##	def on_set_date(x):
##		self.close()
##		self.emit_signal(None, None, x)
##	submenu = QtGui.QMenu(self)
##	submenu.setTitle("Dates")
##	submenu.setIcon(qicons2.view.calendar.getQIcon())
##	self.addMenu(submenu)
##
##	if self.data['entity_type']=='Task':
##		self.form = Ui_Form(submenu, **self.data)
##	elif self.columnConfig.step=='breakdown':
##		import qshot.entities.task.page.task_menu as task_menu
##		reload(task_menu)
##
##		try:
##			kwargs = dict((str(k), v) for k,v in self.data.items())
##			self.form = task_menu.Ui_Form__SOLAN_BREAKDOWN(submenu, **kwargs)
##		except:
##			print 'Failed to build breakdown date widget'
##	else:
##		#start_date, due_date = None, None
##
##		if len(self.selected)==1:
##			step = self.columnConfig.step
##			tasks = [t for t in self.data['tasks'] if t['step']==step]
##			if tasks:
##				#	start_date, due_date = tasks[0]['start_date'], tasks[0]['due_date'],
##				data = dict((str(k),v) for k, v in tasks[0].items())
##				self.form = Ui_Form(submenu, **data)
##			else:
##				self.form = Ui_Form(submenu)
##				submenu.setDisabled(True)
##		else:
##			self.form = Ui_Form(submenu)
##		# todo: assert that tasks exist, dim if not
##
##	if self.first.sourcedata['projectname'] == 'solan2':
##		self.form.startDateLabel.hide()
##		self.form.f_start_date.hide()
##		self.form.deadlineLabel.setText('Shoot Date')
##		self.form.f_due_date.setDisplayFormat(QtGui.QApplication.translate("Form", "MMM d, yyyy", None, QtGui.QApplication.UnicodeUTF8))
##
##
##	self.form.signal_set_task_multiple_values.connect(on_set_date)
##	#self.form.signal_set_task_multiple_values.connect(lambda x: self.close())
##
##	wac=QtGui.QWidgetAction(submenu)
##	wac.setDefaultWidget(self.form)
##	submenu.addAction(wac)
##	self.parent_menu.addSeparator()
##


