# -*- coding: utf-8-*-
from __future__ import print_function, absolute_import

import time
import traceback
from qshot import api, _entity_hash
import qshot.sql.model as m

from qshot import loggers
from qshot.qsix import long
LOG = loggers.getLogger(__name__)

PRINT_LOG = True
LOG_TEXT = []

##def timing(func):
##	def wrapper(*args, **kwargs):
##		name = str(func).split(' ')[1]
##		tm = time.time()
##		result = func(*args, **kwargs)
##		print '%s: %s seconds' % (name, round(time.time()-tm, 3))
##		return result
##	return wrapper

##def check_cut_duration():
##	shots = m.Shot.find(m.Shot.projectname=='hakkebakke')
##	for s in shots:
##		if s.cut_duration != s.cut_out - s.cut_in + 1\
##		   and (s.cut_out, s.cut_in) != (0,0):
##			raise Exception('cut_duration')

def _update_attr(entity, key, value, dry_run=False, changes=None,
                 this_is_a_preview_for_fucks_sake=False):
	# Esto es tán rematadamente erroneo. Alguien ha debido estar borracho
	# mientras editaba la animática
	assert dry_run in (None, True, False, 0, 1), TypeError('dry_run')
	# hack: Ignore dry_run argument, some other things fail when it's False
	dry_run = False
	old_value = getattr(entity, key)
	if old_value != value:
		if not any([dry_run, this_is_a_preview_for_fucks_sake]):
			if not (this_is_a_preview_for_fucks_sake
			        or (old_value in ('',None) and value in (None,''))):
				LOG.nag2('<%s %s> %s = %s' % (entity.entity_type,
					                          entity.code, key, value))
			setattr(entity, key, value)

		if changes is not None:
			assert isinstance(changes, dict)
			if isinstance(old_value, long):
				old_value = int(old_value)
			if isinstance(old_value, (m.Base, api.Entity)):
				old_value =_entity_hash(old_value, minimal=True)
			if isinstance(value, (m.Base, api.Entity)):
				value =_entity_hash(value, minimal=True)
			changes[key] = (old_value, value)
		#LOG.nag2('    Set %s.%s = %s > %s' % (entity.code, key, old_value, value), spaces=4)
		return True
	return False

def _extract_shotdata(shots, strip_thumbnails=False):
	pickleshots = {}
	if isinstance(shots, dict):
		shots = list(shots.values())
	for s in shots:
		if 'project' not in s.DATA:
			s.project
		if 'sequence' not in s.DATA:
			s.project
		s = s.extract()
		#s['CUT'] = s['CUT'].__dict__
		s.pop('CUT', None)
		s.pop('thumbnail', None)
		s['sequence'] = s.get('sequence',{}).get('ID')
		s['project'] = s['project']['ID']
		s['versions'] = [v['id'] for v in s.get('versions', {})]
		pickleshots[s['code']] = s
	return pickleshots


##def apply_audio_damnit():
##	# Audio was created but Qshot not updated w audio info. Investigate later
##	shots = Shot.find(Shot.projectname=='nsb_app_2017')
##	for s in shots:
##		s.audio = r"P:\nsb_app_2017\footage\%s\audio\%s_v001.wav" % (s.seqname, s.code)
##		s.audio_offset = s.cut_in
##	Shot.commit()
##
##class Stdout(object):
##	def __init__(self, logpath):
##		self.terminal = sys.stdout
##		self.log = open(logpath, "a")
##
##	def write(self, message):
##		self.terminal.write(message)
##		self.log.write(message)
##
##	def flush(self):
##		# Needed for python 3 compatibility.
##		pass


##from ipywidgets import interact, interactive, fixed, interact_manual
##import ipywidgets as widgets
##
##OPTIONS = {}
##def set_bool(key, **kwargs):
##    OPTIONS.update(kwargs)
##    print kwargs
##
##interact(lambda x: set_bool(x, 'DO_IT'), VAGINA_SALAT=False)
##interact(lambda x: set_bool(x, 'DRY_RUN'), x=False)

