# poopy hacks to preserve some compatibility with older projects

from qshot import filesys

def path_from_entity(entity, step, default_devfile=False, default_pubfile=False):
	return filesys.path_from_entity(
		entity, step,
		default_devfile=default_devfile,
		default_pubfile=default_pubfile
	)