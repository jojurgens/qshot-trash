from __future__ import print_function as _pr
if __name__=='__main__':
	import os, sys, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

from qshot import api
import qshot.api.slate as api_slate
from qshot.sql.model import Slate, Shot, Task, Take
import qshot.sql.events
import qshot.sql.helpers as sqh

DRY_RUN = 'dev' in __file__.lower()
DRY_RUN = False

def find_misnamed_takes(projectname):
	slates = Slate.find(Slate.projectname==projectname,
						#Slate.takes.any(),
						joined_load=['takes'])
	for sl in slates:
		for t in sl.takes:
			if sl.code not in t.code:
				print('%s (%s)' % (t.code, sl.code))


def assign_to_sequence(projectname='kardemommeby'):
	slates = Slate.find(Slate.projectname==projectname,
	                    Slate.shots.any(),
	                    ~Slate.sequences.any(),
						#Slate.status.notin_(ignore_statuses),
						joinedload=['shots', 'sequences'])
	slates_wo_seqs = [sl.id for sl in slates]

	slates2 = Slate.find(Slate.projectname==projectname,
	                    ~Slate.shots.any(),
						joinedload=['shots'])
	slates_wo_shots = [sl.id for sl in slates2]

	slates_all = Slate.find(Slate.projectname==projectname,
	                    #Slate.shots.any(),
	                    #~Slate.sequences.any(),
						#Slate.status.notin_(ignore_statuses),
						joinedload=['shots', 'sequences'])
	for sl in slates_all:
		if not sl.shots:
			assert sl.id in slates_wo_shots
			assert sl.id not in slates_wo_seqs
			#assert sl.sequences
			#assert not sl.seqcount
			#assert not sl.seqnames
		elif not sl.sequences:
			assert sl.id not in slates_wo_shots
			assert sl.id in slates_wo_seqs
			assert not sl.seqcount
			assert not sl.seqnames
			assert sl.shotnames
		else:
			assert sl.id not in slates_wo_shots
			assert sl.id not in slates_wo_seqs
			assert sl.sequences
			assert sl.shots
			assert sl.seqcount
			assert sl.seqnames
			assert sl.shotnames

	Slate._API_UPDATE_SLATE = True
	for sl in slates:
		assert not sl.sequences
		assert sl.shots
		seqs = list(set([sht.sequence for sht in sl.shots]))
		print('%s: %s (%s) - %s' % (sl.code, [x.code for x in seqs],
		                            [x.code for x in sl.shots], sl.status))
		sl.sequences = list(set(seqs))
		api_slate._set_name_and_count_columns(sl, 'sequences', commit=False)
	Slate.commit()


if __name__=='__main__':
	assign_to_sequence('kardemommeby')