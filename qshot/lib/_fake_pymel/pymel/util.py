_paths = {
    'MAYA_SCRIPT_PATH': '',
    'MAYA_PLUG_IN_PATH': ''
}

def putEnv(name, data):
	global _paths
	_paths[name] = data

def getEnv(name):
	global _paths
	return _paths[name]