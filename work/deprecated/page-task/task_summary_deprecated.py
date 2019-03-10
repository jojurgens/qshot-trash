
class TaskSummaryDelegate(qgrid_delegates.BaseDelegate):
	def paint(self, painter, option, index):

		# draw the date
		##if (PAINT_DATES or entity_type=='Asset')\
		##   and task.get('step') == 'block' \
		##   and task['projectname']=='knutsen'\
		##   and status not in ('wtg','omt','fin',''):
		##	if r.width() > 30 and show_time_range or not TASK_DISPLAY['show_time_range']:
		##		self._paintDates(painter, option, index, r,
		##						  task.get('step'), status, due, cell)
		##elif PAINT_DAYS_REMAINING\

		if self._paint_id_on_empty_tasks(task, painter, r, TEXTCOLORS):
			return

		due = task.get('due_date')
		status = task.get('status')

		due = task.get('due_date')
		status = task.get('status')

		##if PAINT_DATES or entity_type=='Asset':
		##	if not TASK_DISPLAY['show_time_range']:
		##		show_time_range = True
		##	else:
		##		show_time_range = _showDates(status, task.get('start_date'), due)

		##if _TIMING:
		##	_TIMING['paint-3 dates'] += time.time()-tm1
		##	tm1 = time.time()

		self._paintStatusIcon(cellDataX['pixmap'], r, option, painter)
		# ---------------------------------------------------------------------
		# PAINT USERNAME

		if (status not in ('wtg','omt','',None) \
		    or task['projectname']=='olsenbanden_2016'):
			# DRAW DAYS REMAINING
			self._paintDays(painter, option, task, r, TEXTCOLORS)

	def _paintDates():



		##if due < dt.date.today()\
		##   and data.cockValue['status'] not in ('',None,'omt','fin','cmpt','wtg'):
		##	fontColor = QtGui.QColor(255,76,76)
		##	painter.setPen(fontColor.toRgb())
		##else:

		##if data.cockValue['link_type'] == 'Sequence':
		##	painter.drawText(r.x()+40, r.y() + line_height, r.width() - 1, r.height() - 2,
		##		             Qt.AlignLeft | Qt.AlignTop, data.cockValue['_metadata'])



	if qshot._timing.OPTIONS['tx_delegates-getColor']:
		TIMING_COLOR = qshot._timing.MAIN_TIMING['tx-tasksummary-getColor']
	else:
		TIMING_COLOR = False

	def getColors2019_FUCK_NO(self, painter, option, index, columnConfig,
	                          itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		if TIMING_COLOR:
			tm_total = time.time()

##		#if self.gridColors2016['colors_updated_by_gui']:
##		#	self.cachedColors()
##		if not self._cachedColors:
##			# the contents of this is lost when running qshot.lib.refresh
##			self.cachedColors()


		HOVER = self.delegateConfig['hoverRows']\
	        and (option.state & QtGui.QStyle.State_MouseOver)
		SELECTED = option.state & QtGui.QStyle.State_Selected
		if TIMING_COLOR:
			TIMING_COLOR['option.state'][1] += time.time()-tm_total
			TIMING_COLOR['option.state'][0] += 1
			tm1 = time.time()

		STEPCOLOR = self.colorConfig(columnConfig)

		if SELECTED:
			if index.row() % 2==0:
				backgroundColor = STEPCOLOR['qbrushSelectedDark']
				if HOVER:
					backgroundColor = STEPCOLOR['qbrushSelectedHoverDark']
			else:
				backgroundColor = STEPCOLOR['qbrushSelected']
				if HOVER:
					backgroundColor = STEPCOLOR['qbrushSelectedHover']

			self.__colorWhere = 2
			if TIMING_COLOR:
				TIMING_COLOR['highlightSelectedRow'][0] += 1
				TIMING_COLOR['highlightSelectedRow'][1] += time.time()-tm1

		elif HOVER:
			#if index.row() % 2==0:
			backgroundColor = STEPCOLOR['qbrushHover']
			#else:
			#	backgroundColor = STEPCOLOR['qbrushHoverDark']
			self.__colorWhere = 8
			if TIMING_COLOR:
				TIMING_COLOR['hover'][1] += time.time()-tm1
				TIMING_COLOR['hover'][0] += 1
		else:
			# default colors
			if self.delegateConfig['alternatingRowColors']\
		       and self.__class__.__name__ != 'HtmlBoxDelegate':
				# alternating light/self.dark rows
				if index.row()%2==0:
					# dark/light are wrong!
					backgroundColor = STEPCOLOR['qbrushDarker']
					self.__colorWhere = 9
				else:
					# no alternating colors in boxView
					backgroundColor = STEPCOLOR['qbrush']
					self.__colorWhere = 10
				if TIMING_COLOR:
					TIMING_COLOR['default backgroundColor'][1] += time.time()-tm1
					TIMING_COLOR['default backgroundColor'][0] += 1
			else:
				backgroundColor = STEPCOLOR['qbrush']
				self.__colorWhere = 11

# Do all TaskSummary timing separate from the rest of delegate timing,
# since Im not certain all values are tracked the same way as in BaseDelegate.getColors2019()
##		if TIMING_DELEGATES:
##			TIMING_DELEGATES['BaseDelegate.getColors'][0] += 1
##			TIMING_DELEGATES['BaseDelegate.getColors'][1] += time.time()-tm1
##			TIMING_DELEGATES['BaseDelegate.getColors-total'][1] += time.time()-tm_total
##			TIMING_DELEGATES['BaseDelegate.getColors-total'][0] += 1

		return STEPCOLOR['textColor'], backgroundColor



# Pretty decent refactor:

"""
+-------------------------+--------+-------+-----+
|                     col |   time | calls | avg |
+-------------------------+--------+-------+-----+
|             paint_total | 12.515 |       |     |
|                 paint-5 |  5.061 |       |     |
|                 paint-4 |  3.802 |       |     |
|    paint_days_remaining |  1.772 |       |     |
|                 paint-7 |  0.925 |       |     |
|                paint-1a |    0.5 |       |     |
|                 paint-6 |  0.181 |       |     |
| paint-2 paintBackground |  0.115 |       |     |
+-------------------------+--------+-------+-----+

+-------------------------+-------+-------+-----+
|                     col |  time | calls | avg |
+-------------------------+-------+-------+-----+
|             paint_total | 1.516 |       |     |
|                paint-1a | 0.525 |       |     |
|                 paint-6 | 0.294 |       |     |
|    paint_days_remaining | 0.215 |       |     |
| paint-2 paintBackground | 0.192 |       |     |
|                 paint-5 | 0.033 |       |     |
|                 paint-7 | 0.018 |       |     |
|                 paint-4 | 0.017 |       |     |
+-------------------------+-------+-------+-----+
"""




PAINT_DATES = True
PAINT_DAYS_REMAINING = True
PAINT_EMPTY = False


##import qshot.icons2 as qicons
##
##def set_date(self):
##	reloax(timedate)
##	data = self._rowSourceData.get(self._columnConfig.code)
##	self.dateValue = data and data or ''
##	self.value_sort = self.dateValue
##	if self.dateValue:
##		self.dateValue_display = '%s\n%s' %\
##		    (self.dateValue.strftime('%B %d'), timedate.pretty_day(self.dateValue))
##		if self.dateValue == dt.date.today():
##			self.pixmap = qicons.icons.calendar12.getQPixmap()
##		elif self.dateValue < dt.date.today():
##			self.pixmap = qicons.arrow.thin_left_8.getQPixmap()
##		else:
##			self.pixmap = qicons.arrow.thin_right_8.getQPixmap()
##
##	else:
##		self.dateValue_display = ''


"""
Always show task dates (hege request)
def show_dates(status, start_date, due_date):
	'''Returns True task is in progress OR given start and/or due dates are
	no later than the week after the current one.'''
	if status in ('ip','rev','apr'):
		return True
	elif status=='fin':
		return False
	else:
		if (start_date, due_date) == (None, None):
			return False
		elif start_date is None:
			return due_date <= NEXT_WEEK[1]
		elif due_date is None:
			start_date <= NEXT_WEEK[1]
		else:
			return start_date <= NEXT_WEEK[1] or due_date <= NEXT_WEEK[1]
"""
# hege says ALWAYS SHOW
def show_dates(status, start_date, due_date):
	if status in (None, '', 'ip','rev','apr'):
		return 1
	elif status in 'fin':
		return 0
	else:
		if (start_date, due_date) == (None, None):
			return 0
		return 1

if 1:
	# BUG #37371 Task display options are broken (show_all_tasks etc)
	"""
##		if not TASK_DISPLAY['show_all_tasks']:
##			if not show_time_range and status == 'wtg':
##				if not (TASK_DISPLAY['show_assigned_waiting']\
##						and cell['dateValue']['usernames'])\
##				   or (not TASK_DISPLAY['show_unassigned_waiting']\
##					   and not cell['dateValue']['usernames']):
##					self.drawGrid(painter, option, index)
##					return
##			elif not show_time_range and status == 'omt':
##				if not (TASK_DISPLAY['show_assigned_omit']\
##						and cell['dateValue']['usernames'])\
##				   or (not TASK_DISPLAY['show_unassigned_omit']\
##					   and not cell['dateValue']['usernames']):
##					self.drawGrid(painter, option, index)
##					return




##	def set_task_display_option(self, what):
##		# This doesnt belong here at all if we're supposed to write kosher
##		# object oriented coe. But let's just get it done, m'kay?
##		import qshot.entities.task.page.task_cell as task_cell
##		if what == 'show_all_tasks':
##			task_cell.SHOW_ALL_TASKS = not task_cell.SHOW_ALL_TASKS
##		if what == 'show_assigned_waiting':
##			task_cell.SHOW_ASSIGNED_WAITING = not task_cell.SHOW_ASSIGNED_WAITING
##		if what == 'show_unassigned_waiting':
##			task_cell.SHOW_UNASSIGNED_WAITING = not task_cell.SHOW_UNASSIGNED_WAITING
##		if what == 'show_assigned_omit':
##			task_cell.SHOW_ASSIGNED_OMIT = not task_cell.SHOW_ASSIGNED_OMIT
##		if what == 'show_unassigned_omit':
##			task_cell.SHOW_UNASSIGNED_OMIT = not task_cell.SHOW_UNASSIGNED_OMIT
##		if what == 'show_time_range':
##			task_cell.SHOW_TIME_RANGE = not task_cell.SHOW_TIME_RANGE
##		self.VIEW.model().layoutChanged.emit()
	"""
##def paintTooltip(self, option, index, task):
##	try:
##		r = option.widget.rect
##		pos = option.widget.mapToGlobal(QtCore.QPoint(r.x(), r.y()))
##		QtGui.QToolTip.showText(pos, task, self.parent())
##	except Exception as err:
##		prinxt err

##def set_breakdown_date(rows):
##	import datetime.datetime as dt
##	self.signal_set_task_multiple_values.emit(values)

class TaskHtmlTooltip(object):
	def task_summary(self, task, webpage=False):
		data = task.copy()

		if data['status_changed']:
			##statchanged = prdate.task_summary_pretty_date(data['status_changed'], '%b %d')[0].replace('\n','<br>')
			data['status_changed_str'] = data['status_changed'].strftime('%b %d, %Y')

			# task_summary_pretty_date is deprecated, but we don't use dates on tasks anyway
			##		if data['start_date']:
			##			datestr, icon = prdate.task_summary_pretty_date(data['start_date'], '%b %d')
			##			datestr = datestr.replace('\n', '`br^')
			##			data['start_date_pretty'] = datestr
			##		else:
			##			data['start_date_pretty'] = ''
			##
			##		if data['due_date']:
			##			datestr, icon = prdate.task_summary_pretty_date(data['due_date'], '%b %d')
			##			datestr = datestr.replace('\n', '`br^')
			##			data['due_date_pretty'] = datestr
			##		else:
			##			data['due_date_pretty'] = ''



		##	<tr>{tdr}{f}Last Update: {/f}</td><td> {updated_by_str} / {updated_at}</td></tr>
		##	from qshot.lib.helpers import str_plural
		##	if CONFIG.IS_DEV:
		##		html = html.split('</table>')
		##		html = html[0] + ('<tr>{tdr}{f}Id: {/f}</td><td> {id}</td></tr></table>'
		##		                  '<tr>{tdr}{f}Code: {/f}</td><td> {code}</td></tr></table>')
		if not webpage:
			pass
			#html = html.replace('Status', data['code'])#.replace('Due Date', 'First Due Date')
			##		if isinstance(data['_metadata'], basestring): data['_metadata'] = task['_metadata'] = eval(task['_metadata'])

		# I *think* this gives us rows per status of finished shots and percentage - believe this is only for sequence page
		if isinstance(data['_metadata'], list):
			0
	def _create_entry(self, task, data, webpage=False):
		if 'days' in entry: # maybe not on assets?
			entry['actual_days'] = len(entry['days'])
			entry['start']       = self.prettydate(entry['days'][0]['date'])
			entry['end']         = self.prettydate(entry['days'][-1]['date'])
		else:
			entry['actual_days'] = entry['start'] = entry['end'] = ''


class TaskHtmlTooltip_to_webpage(TaskHtmlTooltip):
	def write_html(self, projectname, steps):
		from qshot.sql.model import Task
		all_tasks = Task.find(Task.sequence_id!=None,
		                      Task.projectname==projectname)
		all_tasks = [t.extract() for t in all_tasks]
		tasks = {}
		for t in all_tasks:
			if 'cache_anim' in t['code']:
				seq,step = t['code'].split('_')[0], 'cache_anim'
			else:
				try:
					seq,step = t['code'].split('_')
				except:
					seq,step = t['code'].split('_')[0], '???'

			tasks.setdefault(seq, {})
			tasks[seq][step] = t

		HTML = ["""
        `head^
          `style type="text/css"^
            td { font-size: 12px;
                 width: 250px;
                 font-family: Arial, Verdana, sans-serif; }
          `/style^
        `/head^
        `body^"""]

		for seq in sorted(tasks.keys()):
			HTML.append('<tr>')
			for step in steps:
				task = tasks[seq].get(step)
				HTML.append('<td valign=top style="border: 1px solid rgb(188,188,188); padding:2px">')
				if task:
					HTML.append(task_summary(task, True))
				HTML.append('</td>')
			HTML.append('</tr>')
		HTML.append('</table>')

		HTML = '\n'.join(HTML)
		HTML = HTML.replace('`','<').replace('^','>')
		from qshot import Path
		Path(r'c:\qvisten_pipeline\task_summary_%s.html'%projectname).write(HTML)

##if __name__=='__main__':
##	write_html('elias', ('layout','block','anim','sim','light','comp'))
##	#write_html('solan2',  ('shoot','cleanup','vfx','comp'))