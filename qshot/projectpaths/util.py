__all__ = ['is_local']

def is_local(f):
	if f.lower().startswith('c:/qvisten/solan')\
	   or f.lower().startswith('c:/qvisten/hakkebakke'):
		# goddamn symlink hack
		return False
	return f[:2].lower() in ('c:', 'd:', 'e:', 'f:', 'h:', 'i:', 'j:', 'k:')