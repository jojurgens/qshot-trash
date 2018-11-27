from projectpaths import ProjectPaths, Editorial, Output

def is_local(f):
	return f[:2].lower() in ('c:', 'd:', 'e:', 'f:', 'h:', 'i:', 'j:', 'k:', 'x:')