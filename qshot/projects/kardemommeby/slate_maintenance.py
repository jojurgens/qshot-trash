if __name__=='__main__':
	import os, sys, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)


import qshot.api.slate as api_slate
from qshot.sql.model import Slate

def slate_maintenance(projectname):

	slates = Slate.find(Slate.projectname==projectname, joined_load=['shots'])

	omit = []
	for slate in slates:
		if slate.status=='omt':
			continue
		if slate.name.startswith('q666'):
			continue
		if not slate.shots:
			print('Slate has no shots: %s' % slate.code)
			omit.append(slate)

		if all([s.retired for s in slate.shots]):
			print('Slate only has deleted shots: %s' % slate.code)
			omit.append(slate)

		if all([s.status=='omt' for s in slate.shots]):
			print('Slate only has omitted shots: %s - %s'
				  % (slate.code, ','.join([s.code for s in slate.shots])))
			omit.append(slate)

	if omit:
		print('-'*80)
		print('Press Enter to omit %i slate%s: %s'
			  % (len(omit), '' if len(omit)==1 else 's',
				 ', '.join([slate.code for slate in omit])))
		raw_input('')

		for sl in omit:
			sl.status='omt'
		Slate.commit()

if __name__=='__main__':
	print('-'*80)
	slate_maintenance('kardemommeby')

