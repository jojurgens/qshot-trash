from maintenance import *

@timing
def solan_puppet_count():
	print 'solan_puppet_count'
	all_shots = sqh.execute('SELECT id FROM Shot where project_id=409 and retired=0')
	all_shots = [x['id'] for x in all_shots]
	puppet_count = sqh.execute(
		"""SELECT Shot.id AS shot_id, COUNT(Asset_1.id) AS puppet_count
	       FROM Shot
	       LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
	                        JOIN Asset AS Asset_1 ON Asset_1.id = x_Shot_Asset_1.Asset_id) ON Shot.id = x_Shot_Asset_1.Shot_id
	       WHERE Shot.project_id = 1000
	         AND Shot.retired = 0
	         AND Asset_1.retired = 0
	         AND Asset_1.type = 'char'
	       GROUP BY Shot.id""")
	shots_w_puppets = {}
	for i, pupp in enumerate(puppet_count):
		print ('Puppet Count %i of %i: Shot %i > %i'%((i+1), len(puppet_count),
		                                 pupp['shot_id'],pupp['puppet_count']))
		shots_w_puppets[pupp['shot_id']] = \
			('UPDATE Shot SET sm_puppet_count={puppet_count} '
			 'WHERE id={shot_id}').format(**pupp)

	no_pupp_for_you = []
	for shot_id in all_shots:
		if shot_id not in shots_w_puppets:
			no_pupp_for_you.append('UPDATE Shot SET sm_puppet_count=0 '
						           'WHERE id=%i' % shot_id)

	print sqh.execute(';\n'.join(shots_w_puppets.values()))
	print sqh.execute(';\n'.join(no_pupp_for_you))
	print 'done puppy'

if __name__=='__main__':
	solan_puppet_count()