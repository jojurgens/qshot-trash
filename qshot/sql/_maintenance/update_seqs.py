from __future__ import print_function

if __name__=='__main__':
	import os, sys, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

from qshot.sql.model import Sequence, Shot

PROJECTS = [
	'kutoppen2',
	'knutsen2',
	'kardemommeby',
	'heltsuper'
	]


def do_it(project, interactive=True):
	seqs = Sequence.find(Sequence.projectname==project)
	update = []
	for seq in seqs:
		prnt = []
		shots = Shot.find(Shot.sequence_id==seq.id, joinedload=['assets'])
		#print seq.code
		chars, sets, tod = [], [], []
		for s in shots:
			chars.extend([ass.code for ass in s.assets if ass.type.lower()=='char'])
			sets.extend([ass.code for ass in s.assets if ass.type.lower()=='set'])
			if s.time_of_day:
				tod.append(s.time_of_day)

		chars, sets, tod = ', '.join(sorted(set(chars))), ', '.join(sorted(set(sets))), ', '.join(sorted(set(tod)))
		sets = sets[:64]
		for label, new, old in [
			('chars', chars, seq.char_names),
			('sets', sets, seq.location),
			('tm of day', tod, seq.time_of_day)]:
			if new != old:
				prnt.append((label, new))
		if prnt:
			print( '\n' + seq.code)
			for label, data in prnt:
				print('%s: %s' % (label, data))
			print( '-' * 80)

##		print 'chars: %s' % chars
##		print 'sets: %s' % sets
##		print 'tm of day: %s' % tod
		update.append((seq, chars, sets, tod))

	if interactive:
		raw_input('\nPress Enter to apply changes, or close this window')

	for seq, chars, sets, tod in update:
		isinstance(seq, Sequence)
		seq.char_names = chars
		seq.location = sets
		seq.time_of_day = tod
		seq.commit()

if __name__=='__main__':
	if len(sys.argv)==1:
		while 1:
			project = raw_input('Enter 1 for Kardemommeby, 2 for Helt Super, or type the project code:\n')

			if project=='1':
				project = 'kardemommeby'
			elif project=='2':
				project = 'heltsuper'

			do_it(project, interactive=True)

			print( '\nFinished updating %s' % project)
			print('\n\n')
	else:
		do_it(sys.argv[1], interactive=False)
