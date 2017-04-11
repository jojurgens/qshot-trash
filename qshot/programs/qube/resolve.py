import warnings
import qshot
from qshot.api._base import resolve

def _handle_error(message, error_level='strict'):
	if error_level=='interactive':
		raw_input(message+'\n')
	elif error_level=='warn':
		warnings.warn(message)
	elif error_level=='print':
		print(message)
	elif error_level=='strict':
		raise qshot.ResolveError(message)

def entities_from_jobname(name, resolve_db=False, error_level='strict'):
	if 'qshot' in name:
		_handle_error('Please select an Arnold or Nuke job')
		return None, None, None
	if name.startswith('[qvisten] '):
		name = name.replace('[qvisten] ','')
	projectname  = name.split(':')[0]

	if ': q' in name:
		shotname = 'q'+name.split(': q')[1][:12]
	elif 'Houdini_sim q' in name:
		shotname = 'q'+name.split('Houdini_sim q')[1][:12]
	elif ': cache ' in name:
		#shotname = 'q'+name.split(': cache ')[1]
		_handle_error('Cannot set statuses on cache tasks')
		return None, None, None
	else:
		_handle_error('Cannot figure out what shot this is')
		return None, None, None

	if '(ass' in name or '(arnold' in name or '(redshift' in name:
		if 'still' in name or 'frame' in name:
			step = 'light'
		else:
			step = 'render'
	elif fnmatch(name, 'cache*anim'):
		step = 'cache_anim'
	elif 'houdini' in name.lower():
		step = 'water'
	elif 'cleanup' in name:
		step = 'cleanup'
	elif 'comp' in name:
		step = 'comp'
	else:
		_handle_error('Cannot figure out what task step this is')
		return None, None, None
	return projectname, shotname, step

if __name__=='__main__':
	print entities_from_jobname('elias: q026.0_s004.0 - main v003 (arnold, Torbjorn.Nymark)')