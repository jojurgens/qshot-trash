import os
ALLOW_UNC = True # Can't remember why it wasnt allowed

def fix_goddamn_unc_paths_hackadoodle(f):
	cls = f.__class__
	if os.name=='nt' and 'qfile02' in f:
		f = os.path.normpath(f)
		if 'qfile02' in f:
			f = f.split('qfile02.qvisten.no')[-1].split('qfile02')[-1]
			f = cls(os.path.join('N:\\', f))
	return f

def is_unc_path(f):
	if ALLOW_UNC:
		return False
	return os.path.normpath(f).startswith('\\\\')

def is_local(f):
	return f[:2].lower() in ('c:', 'd:', 'e:', 'f:')