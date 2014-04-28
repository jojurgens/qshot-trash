##def find_tasks(conditions=None,
##               dates=None,
##               columns=None,
##               group_by=None,
##               order_by=None,
##               exclude_omitted=True,
##               joinedload=None):
####	if conditions and not dates: # TEMP HACK - DONT LOAD ALL
####		if len(conditions['conditions'])==2\
####		   and sorted([conditions['conditions'][0][0],conditions['conditions'][1][0]]):
####			conditions['conditions'].append(['status', 'is', ['ip','rev','apr','rej']])
##
##	queryset = QuerySet('Task', conditions,
##	                    columns = columns,
##	                    group_by = group_by,
##	                    order_by = order_by,
##	                    exclude_omitted = exclude_omitted,
##	                    joinedload = joinedload)
##	q = queryset.query
##
##	start = m.Task.start_date
##	end   = m.Task.due_date
##
##	if dates:
##		date, what, when, custom = \
##		    dates.get('date'), dates.get('what'), dates.get('when'), dates.get('custom')
##
##		if custom:
##			if custom=='Previous Week':
##				days = get_days_in_week(offset=-1)
##			elif custom=='This Week':
##				days = get_days_in_week()
##			elif custom=='Next Week':
##				days = get_days_in_week(offset=1)
##			elif custom=='Previous Month':
##				days = get_days_in_month(offset=-1)
##			elif custom=='This Month':
##				days = get_days_in_month()
##			elif custom=='Next Month':
##				days = get_days_in_month(offset=1)
##
##			first,last = map(str, days)
##			#if what == 'ip':
##			q = q.filter(start<=last, end>=first)
##
##
##		elif date:
##			date = str(date) # for printing
##
##			if what == 'ip':
##				if when == 'on':
##					q = q.filter(start<=date, end>=date)
##				elif when == 'before':
##					q = q.filter(end < date)
##				elif when == 'after':
##					q = q.filter(start > date)
##
##			elif what == 'start':
##				if when == 'on':
##					q = q.filter(start == date)
##				elif when == 'before':
##					q = q.filter(start < date)
##				elif when == 'after':
##					q = q.filter(start > date)
##
##			elif what == 'end':
##				if when == 'on':
##					q = q.filter(end == date)
##				elif when == 'before':
##					q = q.filter(end < date)
##				elif when == 'after':
##					q = q.filter(end > date)
##
##	queryset.query = q
##	return queryset