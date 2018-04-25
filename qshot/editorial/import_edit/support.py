# -*- coding: utf-8-*-

import time
import traceback
from qshot.sql.model import Shot
PRINT_LOG = True
LOG_TEXT = []

def timing(func):
	def wrapper(*args, **kwargs):
		name = str(func).split(' ')[1]
		tm = time.time()
		result = func(*args, **kwargs)
		print '%s: %s seconds' % (name, round(time.time()-tm, 3))
		return result
	return wrapper


def _log(text, level=None, prefix='', verbosity=0, start_time=None, spaces=0):
	#if (level, text, verbosity, start_time) == (None,'',None,None):
	#	text = prefix
	#	prefix = ''
	if not text:
		print
		return
	level = level or 0
	verbosity = verbosity or 0

	tb = traceback.extract_stack()
	linenum = tb[-2][1]
	prefix = ('[%s] ' % prefix) if prefix else tb[-2][2]

	if level <= verbosity:
		if spaces:
			spaces = ' '*spaces
		else:
			spaces = ''
		#if start_time:
		#	LOG_TEXT.append('{linenum:>3}{spaces}{prefix + '{0}{1:>3}  {2:>5}: {3}'\
		#	                .format(prefix, linenum, round(time.time()-start_time, 2), text))
		#else:
		LOG_TEXT.append('{linenum:>5} {spaces}{prefix} - {text}'.format(**locals()))
	if PRINT_LOG:
		print LOG_TEXT[-1]


def check_cut_duration():
	shots = m.Shot.find(m.Shot.projectname=='hakkebakke')
	for s in shots:
		if s.cut_duration != s.cut_out - s.cut_in + 1\
		   and (s.cut_out, s.cut_in) != (0,0):
			raise Exception('cut_duration')


def _update_attr(entity, key, value, dry_run=False, changes=None):
	"""
	Esto es tÃ¡n rematadamente erroneo. Alguien ha debido estar borracho
	mientras editaba la animÃ¡tica"""
	assert dry_run	in (None, True, False, 0, 1), TypeError('dry_run')
	old_value = getattr(entity, key)
	if old_value != value:
		if not dry_run:
			setattr(entity, key, value)
		if changes is not None:
			assert isinstance(changes, dict)
			if isinstance(old_value, long):
				old_value = int(old_value)
			changes[key] = (old_value, value)
			_log('%s - %s = %s > %s' % (entity.code, key, old_value, value), spaces=4)
		return True
	return False


def _extract_shotdata(shots, strip_thumbnails=False):
	pickleshots = {}
	if isinstance(shots, dict):
		shots = shots.values()
	for s in shots:
		s = s.extract()
		#s['CUT'] = s['CUT'].__dict__
		s.pop('CUT', None)
		s.pop('thumbnail', None)
		s['sequence'] = s.get('sequence',{}).get('ID')
		s['project'] = s['project']['ID']
		s['versions'] = [v['id'] for v in s.get('versions', {})]
		pickleshots[s['code']] = s
	return pickleshots


def apply_audio_damnit():
	# Audio was created but Qshot not updated w audio info. Investigate later
	shots = Shot.find(Shot.projectname=='nsb_app_2017')
	for s in shots:
		s.audio = r"P:\nsb_app_2017\footage\%s\audio\%s_v001.wav" % (s.seqname, s.code)
		s.audio_offset = s.cut_in
	Shot.commit()

class Stdout(object):
	def __init__(self, logpath):
		self.terminal = sys.stdout
		self.log = open(logpath, "a")

	def write(self, message):
		self.terminal.write(message)
		self.log.write(message)

	def flush(self):
		# Needed for python 3 compatibility.
		pass