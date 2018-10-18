from __future__ import division#, print_function
import datetime as dt
"""
We have a sickening amount of time and date formatting code all over the place.
This is a feeble attempt to clean it all up.
"""
def sec2str(t, pretty=True, shortname=False, microseconds=None, decimals=None, strip_seconds=0,
            microseconds_treshold=10):
	"""
	**This function is  deprecated - use `seconds_to_string`. It has a filthy bug
	whereby microseconds with leading zeroes come out wrong. For example,
	6.041 seconds is returned as 6.41.**

    Convert a float representing seconds to string.
    For example ``'1 hr, 2 min, 3 sec'`` or ``'01:02:03'``. ::

      >>> sec2str(5000)
      '1 hours, 23 minutes, 20 seconds'
      >>> sec2str(5000, shortname=True)
      '1 hr, 23 min, 20 sec'
      >>> sec2str(5000, pretty=False)
      '01:23:20'

    This is the same as: ::

      >>> t1, t2 = time.time(), time.time() + 1
      >>> time.strftime("%H:%M:%S", time.gmtime(t2-t1))+(".%03d" % (((t2-t1)-int(t2-t1))*1000))
      '00:00:05.653'

      http://code.activestate.com/recipes/511486-sec2str-hmmsssss-formatting-of-floating-point/

	If ``strip_seconds`` is 1 or larger, strip seconds if minutes has same or larger value. ::

	  >>> sec2str(61)
	  '1 minute, 1 second'
	  >>> sec2str(61, strip_seconds=1)
	  '1 minute'
    """
	if t==0:
		return '0 seconds'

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
	if t < 10 and microseconds is None:
		# enforce microseconds for very short periods
		microseconds = True

##	if names:
##		if not isinstance(names, (list,tuple)) or len(names) != 4:
##			raise TypeError('sdskdjsjd')

	if not shortname:
		names = ['hour', 'minute', 'second', 'micro second']
	else:
		names = ['hr', 'min', 'sec', 'ms']

	if t < 0.001 and t > 0.0001:
		return pretty and '%s %s a' % (round(t, 4), names[2]) or '00:00:00'
	if t < 0.0001:
		return pretty and '0.0 %s b' % names[2] or '00:00:00'
	#prinxt t


##	rediv = lambda ll,b : list(divmod(ll[0],b)) + ll[1:]
##	vals = tuple(reduce(rediv,[[t*1000,],1000,60,60]))
##	h,m,s,ms = [int(v) for v in vals]
##	#ms=round(ms,1)

	if decimals and not pretty:
		raise ValueError('decimals must be pretty')

	def plural(number, word):
		if not shortname:
			return word if number==1 else word+'s'
		return word

	def round_ms(sec):
		1
	text = ''
	if pretty:
		if h:
			text = '%s %s, ' % (h, plural(h, names[0]))
		if text or m:
			text += '%s %s, ' % (m, plural(m, names[1]))

		#if ms < 0.10:
		#	ms = round(ms, 3)
		if ms < 0.1:
			ms = round(ms, 3)
		else:
			ms = round(ms, 1)


		def goddamn_seconds():
			#text = ''
			if s or ms:
				if h:
					# Dont show seconds when we're over an hour
					return
				if strip_seconds and (m >= strip_seconds):
					# Skip seconds when number of minutes >= strip_seconds
					return

				if s or ms:
					if (microseconds_treshold >= s
						and ((microseconds and ms) or (ms and s==0))):
						return '%s %s' % (s + ms, plural(s, names[2]))
					elif s:
						return '%s %s' % (s, plural(s, names[2]))
			elif s < 1 and h + m == 0:
				return '%s %s' % (0 + ms, plural(s, names[2]))
			# screw this
			if ms:
				return '%s.%02d %s' % (s, ms, plural(s, names[2]))


		str_seconds = goddamn_seconds()
		if str_seconds:
			text += str_seconds

		if decimals:
			if ',' in text:
				# screw this - ie '7 min, 51 sec'
				pass
			else:
				duration, suffix = text.split(' ')
				if '.' in duration:
					splat = duration.split('.')
					text = '%s.%s %s' % (splat[0], splat[1][0:decimals], suffix)
				else:
					text = '%s.0 %s' % (duration, suffix)

	elif microseconds:
		text = "%02d:%02d:%02d.%02d" % (h,m,s,ms)
	else:
		text = "%02d:%02d:%02d" % (h,m,s)
	text = text.strip()

	for basj in (', 0 minutes, ',', 0 minutes,', ', 0 seconds, ',', 0 seconds,',
	             ', 0 min, ',', 0 min,', ', 0 sec, ',', 0 sec,'):
		text = text.replace(basj, '')
	if text.endswith(','):
		text = text[:-1]
	return text

if __name__=='__main__':
	print '     0.4     ', sec2str(0.4)
	print '     0.04    ', sec2str(0.04)
	print '     0.045   ', sec2str(0.045)
	print '     0.0045  ', sec2str(0.0045)
	print
	print '     6.41    ', sec2str(6.41)
	print '     6.41    ', sec2str(6.41, microseconds_treshold=5), '(ms_treshold=5)'
	print '     6.041   ', sec2str(6.041)
	print '     6.0041  ', sec2str(6.0041)
	print '    16.5     ', sec2str(16.5)
	print '    16.5     ', sec2str(16.5, microseconds_treshold=20), '(ms_treshold=20)'
	print

	print '     0                 -', sec2str(0)
	print '     1                 -', sec2str(1)
	print '     2                 -', sec2str(2)
	print '    59                 -', sec2str(59)
	print '    60                 -', sec2str(60)
	print '    61                 -', sec2str(61)
	print '    61 strip_seconds 1 -', sec2str(61, strip_seconds=1)
	print '    61 strip_seconds 2 -', sec2str(61, strip_seconds=2)
	print '   120                 -', sec2str(120)
	print '   121                 -', sec2str(121)
	print '   121 strip_seconds 1 -', sec2str(121, strip_seconds=1)
	print '   121 strip_seconds 2 -', sec2str(121, strip_seconds=2)
	print '  3599                 -', sec2str(3599)
	print '  3600                 -', sec2str(3600)
	print '  3601                 -', sec2str(3601)
	print ' 23600                 -', sec2str(23600)



def seconds_to_string(seconds):
	if not seconds:
		return ' sec'
	elif seconds < 0:
		return 'Below zero error'
	def mss(ms):
		digits = range(len(ms))
		digits.reverse()
		for i in digits:
			if ms[:i]=='0'*i:
				return ms[:i+1]
	import datetime as dt
	delta = dt.timedelta(seconds=seconds)
	h, m, s = str(delta).split(':')
	if '.' in s:
		s, ms = s.split('.')
	else:
		ms = 0
	h, m, s = map(int, (h,m,s))

	if not h and not m and int(s) < 60 and ms:
		if not s:
			return '0.%s sec' % mss(ms)
		elif ms[0] != '0': # ignore less that :01 microseconds
			return '%i.%s sec' % (s, mss(ms))
		else:
			return '%i sec' % s
	if not h:
		if m and s:
			return '%i min, %i sec' % (m,s)
		elif m:
			return '%i min' % m
		elif s:
			return '%i sec' % s
		else:
			return 'error #934849'
	if h:
		hr_text = 'hours' if h>1 else 'hour'
		if m:
			return '%i %s, %i min' % (h, hr_text, m)
		else:
			return '%i %s' % (h, hr_text)
	return '0 sec'


##if __name__=='__main__':
##	print '-'*50
##	print 'seconds_to_string'
##	print '     0 -', seconds_to_string(0)
##	print '     1 -', seconds_to_string(1)
##	print '     2 -', seconds_to_string(2)
##	print '    59 -', seconds_to_string(59)
##	print '    60 -', seconds_to_string(60)
##	print '    61 -', seconds_to_string(61)
##	#print '    61 -', seconds_to_string(61, strip_seconds=1)
##	#print '    61 -', seconds_to_string(61, strip_seconds=2)
##	print '   120 -', seconds_to_string(120)
##	print '   121 -', seconds_to_string(121)
##	print '  3599 -', seconds_to_string(3599)
##	print '  3600 -', seconds_to_string(3600)
##	print ' 23600 -', seconds_to_string(23600)
##	#FAILS: print '999999 -', seconds_to_string(999999)
##
##if __name__=='__main__':
##	print 'seconds_to_string - test 2'
##	for frames in (1, 12, 23, 24, 25, 26, 27, 47, 48, 49, 143, 144, 145, 146,
##	               1439, 1440, 1443, 1465, 1500, 3000,
##	               80000, 86399, 86400, 87900):
##		seconds = float(frames) / 24
##		result1 = sec2str(seconds)
##		result2 = seconds_to_string(seconds)
####		print '{frames:>5} fr - {sec:>5} sec - old:{result1:>25} - new:{result2:>15} ({frames})'\
####		      .format(sec=round(seconds, 2), **locals())
##		print '{result2:>15}  {frames:>5} fr, {sec:>5} sec'\
##		      .format(sec=round(seconds, 2), **locals())