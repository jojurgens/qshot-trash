if __name__=='__main__':
	import os, sys, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

from qshot.sql.model import Shot
from qshot.api.duplicate import duplicate_shot

if __name__=='__main__':
	print ('\nPlease type the database id of the shot you want to create subshots for,'
		   '\nthen press Enter') # 26862
	shot_id = raw_input('')

	master = Shot.find(Shot.id==int(shot_id))

	if not master:
		print '\nError: Found no shot with given database id'
	else:
		print "\nFound '{code}' in project '{projectname}'".format(**master[0].__dict__)
		raw_input('Press Enter if this is the correct shot')

	print '\nPlease enter number of subshots you want to create'
	num_subshots = raw_input('')

	new_names = []
	existing_children = len(master[0].children)
	abc = list('bcdefghijklmnopqrstuvwxyz')
	for i in range(0, int(num_subshots)):
		letter = abc[i+existing_children]
		new_names.append(master[0].code+letter)

	print 'Qshot will now create the following subshots:'
	print '\n'.join(new_names)
	raw_input('\nPress Enter to continue')

	for new_name in new_names:
		# This won't work if previous subshots have already been deleted
		print 'CREATE %s' % new_name
		new_shot = duplicate_shot(master[0], code=new_name)
		master[0].children.append(new_shot)
		print '-' * 100
	master[0].commit()
	raw_input('\nDone\n')

