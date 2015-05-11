import sys
from export_shots_to_mov import *

if __name__=='__main__':
	PROJECT = sys.argv[1]
	#STEP = sys.argv[2].split(',')
	if PROJECT=='solan2':
		STEPS = ['comp']
		api_movie._sync_movies_versions('solan2', ['shoot', 'comp'])
	else:
		STEPS = ['render','comp']
		api_movie._sync_movies_versions('knutsen', ['layout','anim','block','render', 'comp'])

	shots = get_shots(PROJECT, STEPS)

	export_quicktime('Shot', shots,
	                 create_new = True,
	                 update_existing = True,
	                 update_same = False,
	                 batch = True,
	                 qube = True)
