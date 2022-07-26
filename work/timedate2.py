from __future__ import division#, print_function
from __future__ import print_function
import datetime as dt
from qshot.qsix import map2
"""
We have a sickening amount of time and date formatting code all over the place.
This is a feeble attempt to clean it all up.
"""

class TimeString(object):
	def __init__(self, seconds,
	             pretty = True,
	             shortname = False,
	             microseconds = None,
                 decimals = None,
	             strip_seconds = 0):
##	             microseconds_treshold = 1):
		opt = self._options = locals().copy()
		del self._options['self'], self._options['seconds']
		t = self.total_seconds = seconds
		del seconds
		#if t==0:
		#	self.text = '0 seconds'
		#	return

		# Auto convert a few datatypes
		if isinstance(t, dt.timedelta):
			delta = t
		else:
			delta = dt.timedelta(seconds=t)

		h, m, s = str(delta).split(':')
		if '.' in s:
			s, ms = s.split('.')
			ms = float('0.%s' % ms)
		else:
			ms = 0
		h, m, s = map2(int, (h, m, s))

		#if isinstance(t, (int, long)):
		#	t = float(t)
		#
		#
		if t < 10 and opt['microseconds'] is None and ms >= 0.3:
			# Enforce showing microseconds when value is less than 10 seconds and
			# the microseconds are over a certain value. Too much magic perhaps?
			opt['microseconds'] = True

	##	if names:
	##		if not isinstance(names, (list,tuple)) or len(names) != 4:
	##			raise TypeError('sdskdjsjd')

		if not opt['shortname']:
			self._options['names'] = ['hour', 'minute', 'second', 'micro second']
		else:
			self._options['names'] = ['hr', 'min', 'sec', 'ms']

		self.hours, self.minutes, self.seconds, self.microseconds = h, m, s, ms

	def __str__(self):
		return self.text

	@property
	def text(self):
		t, opt, names = self.total_seconds, self._options, self._options['names']
		h, m, s, ms  = self.hours, self.minutes, self.seconds, self.microseconds

		if ms < 0.1: # why don this here?
			ms = round(ms, 3)
		else:
			ms = round(ms, 1)

		self.tokens = {
            'h': {'value': h,  'text': '%i %s, ' % (h, self._plural(h, names[0]))},
            'm': {'value': m,  'text': '%i %s, ' % (m, self._plural(m, names[1]))},
            's': {'value': s,  'text': '%i %s, ' % (s, self._plural(s, names[2]))},
            'ms': {'value': ms}}

		text = ''
		if h:
			text += self.tokens['h']['text']
		if m:
			text += self.tokens['m']['text']
		if s:
			seconds_str = self._goddamn_seconds()
			if seconds_str:
				text += seconds_str

		if not text and ms:
			text = '%s %s' % (round(ms, 2), self._plural(s, names[2]))
		elif text.endswith(', '):
			text = text[:-2]

		self._text = text
		return text

	def _goddamn_seconds(self):
		h, m, s, ms, opt, names = (self.hours, self.minutes, self.seconds,
		                           self.microseconds, self._options,
		                           self._options['names'])
		#text = ''
		if s or ms:
			if h:
				# Dont show seconds when we're over an hour
				return ''
			if opt['strip_seconds'] and (m >= opt['strip_seconds']):
				# Skip seconds when number of minutes >= opt['strip_seconds']
				return ''

			if s or ms:
				# Oh man, this is way too much trouble
				#treshold_is_larger_or_equal = opt['microseconds_treshold'] >= ms * 10
				ms_enabled = opt['microseconds'] and ms not in (None, 0)
				nothing_else = ms and not any([h, m, s])
				if ms_enabled or nothing_else:
					text = '%s %s' % (s + ms, self._plural(s, names[2]))
					if not text.endswith('s'):
						text += 's'
					return text
				elif s:
					return '%s %s' % (s, self._plural(s, names[2]))
		elif s < 1 and h + m == 0:
			return '%s %s' % (0 + ms, self._plural(s, names[2]))
		# screw this
		if ms:
			return '%s.%02d %s' % (s, ms, self._plural(s, names[2]))
		return ''

	def _plural(self, number, word):
		if not self._options['shortname']:
			return word if number==1 else word+'s'
		return word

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
	def _doprint(label, value, **kwargs):
		comment = kwargs.pop('comment', None)
		value = TimeString(value, **kwargs).text
		if comment:
			print(label+value+' '+comment)
		else:
			print(label+value)

	_doprint('     0.2     ', 0.2)
	_doprint('     0.4     ', 0.4)
	_doprint('     1.2     ', 1.2)
	_doprint('     1.4     ', 1.4)
	_doprint('     10.4    ', 10.4)
	_doprint('     0.04    ', 0.04)
	_doprint('     0.045   ', 0.045)
	_doprint('     0.0045  ', 0.0045)

	_doprint('     2.4     ', 2.4)
	_doprint('     2.04    ', 2.04)

	_doprint('     10.4     ', 10.4)
	_doprint('     10.4     ', 10.4, microseconds=True, comment='microseconds=True')
	_doprint('     10.04    ', 10.04)
	_doprint('     10.045   ', 10.045)
	_doprint('     10.0045  ', 10.0045)

##	_doprint('     6.41    ', 6.41, microseconds_treshold=None, comment='(ms_treshold=None)')
##	_doprint('     6.41    ', 6.41, microseconds_treshold=1, comment='(ms_treshold=1)')
##	_doprint('     6.41    ', 6.41, microseconds_treshold=5, comment='(ms_treshold=5)')
##	_doprint('     6.041   ', 6.041, microseconds_treshold=None, comment='(ms_treshold=None)')
##	_doprint('     6.041   ', 6.041, microseconds_treshold=0.05, comment='(ms_treshold=0.5)')
##	_doprint('     6.0041  ', 6.0041)
##	_doprint('    16.5     ', 16.5)
##	_doprint('    16.5     ', 16.5, microseconds_treshold=20, comment='(ms_treshold=20)')

	_doprint('     0                 ', 0)
	_doprint('     1                 ', 1)
	_doprint('     2                 ', 2)
	_doprint('    59                 ', 59)
	_doprint('    60                 ', 60)
	_doprint('    61                 ', 61)
	_doprint('    61 strip_seconds 1 ', 61, strip_seconds=1)
	_doprint('    61 strip_seconds 2 ', 61, strip_seconds=2)
	_doprint('   120                 ', 120)
	_doprint('   121                 ', 121)
	_doprint('   121 strip_seconds 1 ', 121, strip_seconds=1)
	_doprint('   121 strip_seconds 2 ', 121, strip_seconds=2)
	_doprint('  3599                 ', 3599)
	_doprint('  3600                 ', 3600)
	_doprint('  3601                 ', 3601)
	_doprint(' 23600                 ', 23600)
	_doprint(' 923600                ', 923600)