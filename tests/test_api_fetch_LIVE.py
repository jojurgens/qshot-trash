
import unittest
import qshot
import qshot.api as api
import qshot.sql.model as m
from qshot.lib.helpers import assert_raises, run_test


def names(entities):
	return sorted(set([x.code for x in entities]))

class Test_live_fetch_many_to_many(unittest.TestCase):

	def test_shots_takes(self):
		q = 'q010.0_'
		expect_shot_names = [q+'s001.0', q+'s002.0',
		                     q+'s005.0', q+'s006.0']
		expect_take_names = [q+'s001.0_anim1_t1',   q+'s001.0_bg1_t1',    q+'s002.0_anim1_t1',
		                     q+'s002.0_block 1_t1', q+'s002.0_fg1_t1',    q+'s005.0_anim1_t1',
		                     q+'s005.0_anim2_t1',   q+'s005.0_block_t1',  q+'s005.0_clean1_t1',
		                     q+'s005.0_fg1_t1',     q+'s006.0_anim1_t1',  q+'s006.0_anim2_t1',
		                     q+'s006.0_block1_t1',  q+'s006.0_clean1_t1', q+'s006.0_fg1_t1']

		db_takes = m.Take.find(m.Take.projectname=='hakkebakke',
		                       m.Take.seqname=='q010.0',
		                       joinedload=['shots'])

		assert names(db_takes) == expect_take_names

		db_takes_shots = []
		for x in db_takes:
			db_takes_shots.extend(x.shots)
		assert names(db_takes_shots) == expect_shot_names


		# API
		api_takes = api.find('Take', projectname='hakkebakke', seqname='q010.0')
		assert names(api_takes) == expect_take_names

		api_takes_shots = api_takes._fetch_many_to_many('Shot')
		assert names(api_takes_shots) == expect_shot_names

		# so, this actually works
		# tisss = api.find('Shot', ['takes','is', [x.id for x in api_takes]])

		assert api_takes[0]._shots[0].code == 'q010.0_s001.0'
		shot1 = api_takes[0]._shots[0]

		and_again = shot1[0]._fetch_many_to_many('Take')
		assert names(and_again) == [u'q010.0_s001.0_anim1_t1', u'q010.0_s001.0_bg1_t1']

		and_again = api_takes_shots[0]._fetch_many_to_many('Take')
		assert names(and_again) == [u'q010.0_s001.0_anim1_t1', u'q010.0_s001.0_bg1_t1']



def run():
	run_test(Test_live_fetch_many_to_many)

if __name__=='__main__':
	run()