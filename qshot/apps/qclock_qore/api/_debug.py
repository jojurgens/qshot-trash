# type: ignore
from qshot import sdict



_CAST_QA_ROWS_TO_CLASSES = False
MAP_STUFF = False

class QaHoursRow(sdict):
	def __repr__(self):
		months = 'jan feb mar apr may jun jul aug sep oct nov dec'.split(' ')
		return (u'<QaHoursRow {mo}: {pr}/{ac} ({tot})>'
					.format(mo = months[self.sheet_month+1],
							pr = _fucking_unicode(self.fm_project['name']),
							ac = _fucking_unicode(self.activity_label),
							tot = 'self.total'))

	def copy(self):
		return self.__dict__.copy()

class QoreDay(sdict):
	def __repr__(self):
		return (u'<QoreDay {date}, w{week}: {pr}/{ac} - {hours} hrs>'
				.format(pr = _fucking_unicode(self.fm_project['name']),
						ac = _fucking_unicode(self.activity_label),
						**self.__dict__))

	def __add__(self, other):
		return self.hours + other.hours

	def copy(self):
		return self.__dict__.copy()



class FmActivityRow(sdict):
	def __init__(self, data):
		data = {k: v for k, v in data.items()
				if k not in ('day', 'date', 'qore_crap', 'day_name',
							 'created', 'qore_id', 'comment')}
		super(FmActivityRow, self).__init__(data)

	def __repr__(self):
		return "<FmActivityRow '%s'>" % self.code.encode(errors='xmlcharrefreplace')

class ActivityEntry(sdict):
	"""The original Qore/Filemaker row, with individual columns per day"""
	def __repr__(self):
		return ("<%s %s/%s (%i/%i)>"
				% (self.__class__.__name__,
				   self.name.encode(errors='xmlcharrefreplace'),
				   self.label.encode(errors='xmlcharrefreplace'),
				   self.id, self.number))

class FmHorizontalRow(sdict):
	"""The original Qore/Filemaker row, with individual columns per day"""
	def __init__(self, data):
		super(FmHorizontalRow, self).__init__(data)
		self.activity = ActivityEntry(self.activity)

	def __repr__(self):
		return ("<%s %s>"
				% (self.__class__.__name__,
				   self.code.encode(errors='xmlcharrefreplace')))

class FmVerticalEntry(sdict):
	"""Data extracted fro qa_hours row that has been rotated rows so that one row with 31 day
	coluns is turned into 28 to 31 individual rows"""
	def __repr__(self):
		return ("<%s %s - %s hrs>"
				% (self.__class__.__name__,
				   self.code.encode(errors='xmlcharrefreplace'),
				   self.hours))

class QsActivityRow(FmActivityRow):
	def __repr__(self):
		return "<QsActivityRow '%s'>" % self.name.encode(errors='xmlcharrefreplace')

class FmDayEntry(sdict):
	def __init__(self, data):
		data2 = {k: data[k] for k in ('activity', 'date', 'code',
									  'hours', 'comment')}
		data2['daystr'] = data2['date'].strftime('%a').lower()
		super(FmDayEntry, self).__init__(data2)

	def __repr__(self):
		return (
			u"<FmDayEntry '{code}' {daystr} {date}'>"
			.format(code=self.code.encode(errors='xmlcharrefreplace'),
					daystr=self.daystr,
					date=self.date)
		)

class QsDayEntry(sdict):
	def __init__(self, data):
		data = {k: data[k] for k in ('activity', 'activity_label', 'date',
									 'code', 'hours', 'comment', )}
		data['daystr'] = data['date'].strftime('%a').lower()
		super(QsDayEntry, self).__init__(data)

	def __repr__(self):
		safestr = self.activity_label.encode(errors='xmlcharrefreplace')
		return (u"<QsDayEntry '{activity_label_safe} {username} {daystr} {hours}'>"
				.format(activity_label_safe=safestr, **self))

class QsTaskworkRow(sdict):
	def __repr__(self):
		safestr = self.code.encode(errors='xmlcharrefreplace')
		return (u"<QsTaskworkRow '{code} ({id})'>"
				.format(code = self.code.encode(errors='xmlcharrefreplace'),
						id = self.id))
