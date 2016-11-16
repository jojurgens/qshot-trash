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


##def take_seqname(projectname):
##	takes = m.Take.find(m.Take.projectname==projectname, joinedload=['sequence','shots'])
##	for t in takes:
##		if not t.sequence:
##			if t.seqname:
##				if not t.shots:
##					print 'NO SHOT', t, t.seqname
##				elif t.shots[0].code[:6] != t.seqname:
##					print 'FUCK',t, t.seqname
##				else:	
##					print '%s.seqname=%s' % (t, t.shots[0].seqname)
##		elif t.seqname != t.sequence.code:
##			print t, t.seqname, t.sequence
##		else:
##			if t.seqname!=t.sequence.code\
##			   or t.seqname!=t.shots[0].code[:6]\
##			   or t.seqname!=t.shots[0].seqname:
##				print '\nNOW WHAT THE FUCK'
##				print '  take',t
##				print '  t.seqname',t.seqname
##				print '  t.shot',t.shots[0]
##				print '  t.shot.seqname',t.shots[0].seqname
##				print '  t.shot.sequence',t.shots[0].sequence.code
####			else:
####				print 'ok', t.seqname==t.sequence.code==t.shots[0].code[:6], t,t.seqname,t.sequence
##
##if __name__=='__main__':
##	take_seqname('solan2')
##	print 'boo'