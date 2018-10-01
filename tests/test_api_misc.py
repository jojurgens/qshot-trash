import unittest
from qshot.config import default_projects
import qshot.api.cache as cache

class Test_Functions(unittest.TestCase):

	def test_api_cache(self):
		sabel = default_projects['sabeltann']

		seqcache = cache.SequenceCache()
		seqs = seqcache.get(project_id=sabel['id'])

		q5_a = [x for x in seqs if x['code']=='q005.0'][0]
		q5_b = seqcache.get('q005.0', sabel['id'])
		q5_c = seqcache.get(q5_b['id'])

		assert q5_a is q5_b is q5_c

		q = seqcache.get(2835)
		assert q['project_id'] == 1001


if __name__=='__main__':
	unittest.main()