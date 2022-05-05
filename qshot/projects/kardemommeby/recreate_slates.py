from __future__ import print_function
import qshot.api.slate as api_slate
from qshot.sql.model import Shot, Slate

if __name__=='__main__':

	slates = Slate.find(include_retired=True, joined_load=['takes'])
	for sl in slates:
		if ('q065' in sl.name
			or 'q063' in sl.name
			or 'q065' in sl.shotnames
			or 'q063' in sl.shotnames
			or 'q666' in sl.shotnames
			or 'q666' in sl.shotnames):
			continue
		if sl.takes:
			print('takes', sl)
		elif sl.retired:
			print('retired', sl)
			sl.status = 'rej'
		else:
			sl.code = sl.code.replace('slate', 'zlate')
			sl.status = 'rej'
	Slate.commit()

	shots = Shot.find(Shot.projectname=='kardemommeby',
					  Shot.seqname.notin_(['q063.0', 'q065.0', 'q065.3', 'q065.5']),
					  joined_load=['sequence'])

	num  = 0
	for s in shots:
		if s.sequence.status=='omt':
			continue
		num += 1
		if num==700:
			num = 810
		slatecode = 'slate_%04d' % num
		#print slatecode, s.code
		slate = api_slate.create_slate(s.project, s, code=slatecode)
		#print '{code}/{name} - shots:{shotnames}, sets: {assetnames}'.format(**slate.DATA)
	Slate.commit()