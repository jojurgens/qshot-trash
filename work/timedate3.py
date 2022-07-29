from __future__ import division#, print_function
from __future__ import print_function
import datetime as dt
"""
We have a sickening amount of time and date formatting code all over the place.
This is a feeble attempt to clean it all up.
"""
_SECONDS_IN_YEAR = 31556926
_SECONDS_IN_MONTH = 60 * 60 * 24 * 30

class TimeString(object):
	def __init__(self, seconds,
	             pretty = True,
	             shortname = False,
	             microseconds = None,
                 decimals = None,
	             strip_seconds = 0,
	             microseconds_treshold = 3,
	             microseconds_round = 3):
		"""
		``microseconds_treshold`` - the largest number of seconds where we will
		show microseconds. Default is 1, so 0.1, 1.3 and 2.5 seconds will be '0.1',
		1.3 and 2.5, while for 3 seconds and able, the value is rounded to jnearest
		second - e.g 3.1 > 3, 3.5 > 4
		
		
		"""
		opt = self._options = locals().copy()
		del opt['self'], opt['seconds']
		
		# `seconds` can be int or datetime.timedelta
		if isinstance(seconds, dt.timedelta):
			self._delta = seconds
			self.total_seconds = self._delta.total_seconds()
		else:
			self._delta = dt.timedelta(seconds=seconds)
			self.total_seconds = seconds
		if self.total_seconds < 0:
			raise ValueError('Negative value')
		del seconds
		#if t==0:
		#	self.text = '0 seconds'
		#	return
		#delta = dt.datetime(2020, 01, 02, 2, 2, 2) - dt.datetime(2020, 01, 01, 0, 0, 0)
		#datetime.timedelta(1, 7322)
		
		# To much hassle casting delta to days, hours, etc. Just parse the text
		deltastr = str(self._delta)
		if 'day' not in deltastr:
			self.days = 0
		else:
			splitstr = 'days, ' if 'days, ' in deltastr else 'day, '
			self.days, deltastr = deltastr.split(splitstr)
			self.days = int(self.days)
			
		h, m, s = str(deltastr).split(':')
		h, m = int(h), int(m)
		#h += days * 24		
		del deltastr

		if '.' in s:
			s, ms = s.split('.')
			ms = float('0.%s' % ms)
		else:
			ms = 0
		s = int(s)
		
##		delta = self._delta
##		h = delta.days * 24
##		
##		#remaining_seconds = delta.seconds
##		assert delta.seconds == delta.total_seconds() - (h * 60 * 60)
##		h2 = delta.seconds // 60 // 60
##		s = delta.seconds - (h2*60*60)
##		#+= delta.seconds / 3600
##		m = s / 3600
##		h += self._delta
##		h, m, s = map(int, (h, m, s))
##
##		#if isinstance(t, (int, long)):
##		#	t = float(t)
##		#
##		#
		"""
		if opt['microseconds'] is None:
			if self.total_seconds < opt['microseconds_treshold']:
				if self.total_seconds < 1 or ms >= round(ms, opt['microseconds_round']):
					# Enforce showing microseconds when value of seconds is less than microseconds_treshold seconds and
					# the microseconds are over a certain value. Too much magic perhaps?
					opt['microseconds'] = True
		"""

	##	if names:
	##		if not isinstance(names, (list,tuple)) or len(names) != 4:
	##			raise TypeError('sdskdjsjd')

		if not opt['shortname']:
			self._options['names'] = ['hour', 'minute', 'second', 'micro second']
		else:
			self._options['names'] = ['hr', 'min', 'sec', 'ms']

		self.hours, self.minutes, self.seconds, self.microseconds = h, m, s, ms
##		self.days = 0
##		if self.hours > 24:
##			h, m, s, ms = self.hours, self.minutes, self.seconds, self.microseconds
##			self.days = se
##		self.days = h//24
##		self.weeks = self.days//7
##		self.months = self.days // 30.5 # whatever
##		self.years = self.months // 12 # whatever

	def __str__(self):
		return self.text
	
	def __repr__(self):
		values = ' {hours}h {minutes}m, {seconds}s'.format(**self.__dict__)
		if self.microseconds:
			values += ', %sms' % self.microseconds
		return "<%s (%s - %s) at %s>" % (str(self.__class__).split("'")[1],
		                                 self.text, values,
		                                 hex(id(self)).upper().replace('X', 'x'))
	
	def yearstr(self, precision=201):
		# this code is an absiolute nightmare - but want to get the results exactly
		# as we want first - no matter how much spaghetti, then optimize later.
		# Tried to write it smart first, and it turned into a mess
		if self.days:
			if self.days > 360:
				years = self.days // 365
				remaining_seconds = self.total_seconds - (years * _SECONDS_IN_YEAR) 
				result = self._plural(years, 'year')
				remaining_timestr = self.__class__(dt.timedelta(seconds=remaining_seconds)) 
				remaining_str = remaining_timestr.monthstr()
				return '%s, %s' % (result, remaining_str)
		return '0 years %s' % self.monthstr()
					
	def monthstr(self, precision=1):
		if self.days and self.days >=30:
			months = self.days // 30
			remaining_seconds = self.total_seconds - (60 * 60 * 24 * 30 * months)
			#remaining_seconds2 = self.total_seconds - (60 * 60 * 24 * self.days)
			#assert remaining_seconds == remaining_seconds2
			result = self._plural(months, 'month')
			remaining_timestr = self.__class__(dt.timedelta(seconds=remaining_seconds)) 
			remaining_str = remaining_timestr.daystr()
			#remaining_days = self.days - (month*30)
			return '%s, %s' % (result, remaining_str)
		return '0 months %s' % self.daystr()
	
	def daystr(self):
		weeks = {7: 1, 14: 2, 21: 3}
		if self.days in weeks:
			result = self._plural(weeks[self.days], 'week')
		else:
			result = self._plural(self.days, 'day')
		return result
	
	def _plural(self, number, word):
		if not self._options['shortname']:
			return '%s %s' % (number, word if number==1 else word+'s')
		return '%s %s' (number, word)
	
	def values(self):
		return [self.__dict__[x] for x in ('hours', 'minutes', 'seconds', 'microseconds')]

	def _force_locale(self):
		if ',' in text:
			# screw this - ie '7 min, 51 sec'
			pass
		else:
			duration, suffix = text.split(' ')
			if '.' in duration:
				splat = duration.split('.')
				text = '%s.%s %s' % (splat[0], splat[1][0:self._options['decimals']], suffix)
			else:
				text = '%s.0 %s' % (duration, suffix)


if __name__=='__main__':
	delta1 = (dt.datetime(2020, 2, 7) -
	          dt.datetime(2019, 1, 1))
	#assert str(delta1)=='396 days, 0:00:00'
	
	def test(first, second):
		delta = dt.datetime(*first) - dt.datetime(*second)
		ts = TimeString(delta)
		print(ts.yearstr())
		return ts
		
	ts = test((2020, 1, 7), (2020, 1, 1))	
		
	
	delta2 = (dt.datetime(2020, 01, 02, 2, 2, 2, 66666) -
	          dt.datetime(2020, 01, 01, 0, 0, 0))
	ts2 = TimeString(delta2)
	year = 31556926
	month = year // 12
	one_year = (dt.datetime(2020, 1, 1) -
	            dt.datetime(2019, 1, 1))
	one_year_1_month = (dt.datetime(2020, 1, 1) -
	                      dt.datetime(2019, 2, 1))
	one_year_8_months = (dt.datetime(2020, 1, 1) -
	                      dt.datetime(2019, 2, 1))
	ts3 = TimeString(one_year)
	print(ts3.yearstr())
	
	# years 
	ts3

	
	def _doprint(label, value, **kwargs):
		comment = kwargs.pop('comment', None)
		ts = TimeString(value, **kwargs)
		value = TimeString(value, **kwargs).text
		if comment:
			print(label+ts.text+' '+comment)
		else:
			print(label+ts.text, list(ts.values()))

	_doprint('     0.2     ', 0.2)
	_doprint('     0.4     ', 0.4)
	_doprint('     0.9     ', 0.9)
##	_doprint('     1.2     ', 1.2)
##	_doprint('     1.4     ', 1.4)
##	_doprint('     10.4    ', 10.4)
##	_doprint('     0.04    ', 0.04)
##	_doprint('     0.045   ', 0.045)
##	_doprint('     0.0045  ', 0.0045)
##
##	_doprint('     2.4     ', 2.4)
##	_doprint('     2.04    ', 2.04)
##
##	_doprint('     10.4     ', 10.4)
##	_doprint('     10.4     ', 10.4, microseconds=True, comment='microseconds=True')
##	_doprint('     10.04    ', 10.04)
##	_doprint('     10.045   ', 10.045)
##	_doprint('     10.0045  ', 10.0045)
##
####	_doprint('     6.41    ', 6.41, microseconds_treshold=None, comment='(ms_treshold=None)')
####	_doprint('     6.41    ', 6.41, microseconds_treshold=1, comment='(ms_treshold=1)')
####	_doprint('     6.41    ', 6.41, microseconds_treshold=5, comment='(ms_treshold=5)')
####	_doprint('     6.041   ', 6.041, microseconds_treshold=None, comment='(ms_treshold=None)')
####	_doprint('     6.041   ', 6.041, microseconds_treshold=0.05, comment='(ms_treshold=0.5)')
####	_doprint('     6.0041  ', 6.0041)
####	_doprint('    16.5     ', 16.5)
####	_doprint('    16.5     ', 16.5, microseconds_treshold=20, comment='(ms_treshold=20)')
##
##	_doprint('     0                 ', 0)
##	_doprint('     1                 ', 1)
##	_doprint('     2                 ', 2)
##	_doprint('    59                 ', 59)
##	_doprint('    60                 ', 60)
##	_doprint('    61                 ', 61)
##	_doprint('    61 strip_seconds 1 ', 61, strip_seconds=1)
##	_doprint('    61 strip_seconds 2 ', 61, strip_seconds=2)
##	_doprint('   120                 ', 120)
##	_doprint('   121                 ', 121)
##	_doprint('   121 strip_seconds 1 ', 121, strip_seconds=1)
##	_doprint('   121 strip_seconds 2 ', 121, strip_seconds=2)
##	_doprint('  3599                 ', 3599)
##	_doprint('  3600                 ', 3600)
##	_doprint('  3601                 ', 3601)
##	_doprint(' 23600                 ', 23600)