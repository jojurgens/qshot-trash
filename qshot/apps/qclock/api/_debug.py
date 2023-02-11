# type: ignore
from qshot import sdict



_CAST_QA_ROWS_TO_CLASSES = True
MAP_STUFF = True


class QsActivityRow(sdict):
	def __init__(self, data):
		data = {k: v for k, v in data.items()
				if k not in ('day', 'date', 'qore_crap', 'day_name',
							 'created', 'qore_id', 'comment')}
		super(QsActivityRow, self).__init__(data)

	def __repr__(self):
		return "<QsActivityRow '%s'>" % self.name.encode(errors='xmlcharrefreplace')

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
