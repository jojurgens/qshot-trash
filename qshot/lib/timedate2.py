from __future__ import division#, print_function
import datetime as dt
"""
We have a sickening amount of time and date formatting code all over the place.
This is a feeble attempt to clean it all up.
"""

class Xec2Str(object):
	def __init__(self, xeconds,
	             pretty = True,
	             shortname = False,
	             microseconds = None,
                 decimals = None,
	             strip_seconds = 0):
##	             microseconds_treshold = 1):
		opt = self._options = locals().copy()
		del self._options['self'], self._options['xeconds']
		t = self.total_seconds = xeconds
		del xeconds
		#if t==0:
		#	self.text = '0 xeconds'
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
		h, m, s = map(int, (h, m, s))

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

		self.hours, self.minutes, self.xeconds, self.microseconds = h, m, s, ms

	def __str__(self):
		return self.text

	@property
	def text(self):
		t, opt, names = self.total_seconds, self._options, self._options['names']
		h, m, s, ms  = self.hours, self.minutes, self.xeconds, self.microseconds

		##if t < 0.001 and t > 0.0001:
		##	self._text = opt['pretty'] and '%s %s a' % (round(t, 4), names[2]) or '00:00:00'
		##	return self._text
		##if t < 0.0001:
		##	self._text = opt['pretty'] and '0.0 %s b' % names[2] or '00:00:00'
		##	return self._text
		#prinxt t


		##rediv = lambda ll,b : list(divmod(ll[0],b)) + ll[1:]
		##vals = tuple(reduce(rediv,[[t*1000,],1000,60,60]))
		##h,m,s,ms = [int(v) for v in vals]
		###ms=round(ms,1)

		##if opt['decimals'] and not opt['pretty']:
		##	raise ValueError('decimals/pretty')

		def round_ms(sec):
			1
		#text = ''
		##if opt['pretty']:
		#if h:
		#	text = '%s %s, ' % (h, self._plural(h, names[0]))
		#if text or m:
		#	text += '%s %s, ' % (m, self._plural(m, names[1]))

		#if ms < 0.10:
		#	ms = round(ms, 3)
		if ms < 0.1:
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
			text += self.tokens['s']['text']
		if text.endswith(', '):
			text = text[:-2]
		self._text = text
		return text
		#print text, self.tokens
		#return ''

		#str_seconds = self._goddamn_seconds(h, m, s, ms, opt, names)
		#if str_seconds:
		#	text += str_seconds
	#
		#if opt['decimals']:
		#	self._force_locale(opt['decimals'])
	#
		#elif opt['microseconds']:
		#	text = "%02d:%02d:%02d.%02d" % (h,m,s,ms)
		#else:
		#	text = "%02d:%02d:%02d" % (h,m,s)
		#text = text.strip()
	#
		#for basj in (', 0 minutes, ',', 0 minutes,', ', 0 xeconds, ',', 0 xeconds,',
		#	         ', 0 min, ',', 0 min,', ', 0 sec, ',', 0 sec,'):
		#	text = text.replace(basj, '')
		#if text.endswith(','):
		#	text = text[:-1]
		#self._text = text
		#return text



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

##def Xec2Str(*args, **kwargs):
##	return Xec2Str(*args, **kwargs).text

if __name__=='__main__':
	def doprint(label, value, **kwargs):
		comment = kwargs.pop('comment', None)
		value = Xec2Str(value, **kwargs).text
		if comment:
			print label+value+comment
		else:
			print label+value

	doprint('     0.4     ', 0.4)
	doprint('     0.04    ', 0.04)
	doprint('     0.045   ', 0.045)
	doprint('     0.0045  ', 0.0045)

	doprint('     6.41    ', 6.41)
	doprint('     6.41    ', 6.41, microseconds_treshold=5, comment='(ms_treshold=5)')
	doprint('     6.041   ', 6.041)
	doprint('     6.0041  ', 6.0041)
	doprint('    16.5     ', 16.5)
	doprint('    16.5     ', 16.5, microseconds_treshold=20, comment='(ms_treshold=20)')

	doprint('     0                 ', 0)
	doprint('     1                 ', 1)
	doprint('     2                 ', 2)
	doprint('    59                 ', 59)
	doprint('    60                 ', 60)
	doprint('    61                 ', 61)
	doprint('    61 strip_seconds 1 ', 61, strip_seconds=1)
	doprint('    61 strip_seconds 2 ', 61, strip_seconds=2)
	doprint('   120                 ', 120)
	doprint('   121                 ', 121)
	doprint('   121 strip_seconds 1 ', 121, strip_seconds=1)
	doprint('   121 strip_seconds 2 ', 121, strip_seconds=2)
	doprint('  3599                 ', 3599)
	doprint('  3600                 ', 3600)
	doprint('  3601                 ', 3601)
	doprint(' 23600                 ', 23600)