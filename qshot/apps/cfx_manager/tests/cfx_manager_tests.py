from qshot.apps.cfx_manager import data as cfxdata


import unittest

class TestDataConversion(unittest.TestCase):

    def test_qcache_to_qshot(self):
        qcache_data = {
            's001': {'assets': ['ludvig']},
            's002': {'assets': ['reodor', 'solan']},
            's003': {'assets': ['reodor', 'ludvig']},
            's004': {'assets': ['reodor', 'ludvig', 'solan']},
        }

        expected_output = {
            'ludvig': {
                'groom': {'shots': {'s001': (1, True), 's003': (1, True), 's004': (1, True)}, 'frustum': True},
                'cloth': {'shots': {'s001': (1, True), 's003': (1, True), 's004': (1, True)}, 'frustum': True},
            },
            'reodor': {
                'groom': {'shots': {'s002': (1, True), 's003': (1, True), 's004': (1, True)}, 'frustum': True},
                'cloth': {'shots': {'s002': (1, True), 's003': (1, True), 's004': (1, True)}, 'frustum': True},
            },
            'solan': {
                'groom': {'shots': {'s002': (1, True), 's004': (1, True)}, 'frustum': True},
                'cloth': {'shots': {'s002': (1, True), 's004': (1, True)}, 'frustum': True},
            },
        }

        result = cfxdata.qcache_to_qshot(qcache_data)
        self._assert_dict_equal('qcache_to_qshot', result, expected_output)
        self.assertEqual(result, expected_output)


    def test_inject_qcache(self):
        qshot_data = {
             'ludvig': {
                 'groom': {'shots': {'s001': (2, True), 's002': (666, True)}, 'frustum': True},
                 'cloth': {'shots': {'s001': (2, True), 's002': (777, True)}, 'frustum': False},
             }
        }

        new_qcache_data = {
            's001': {'assets': ['ludvig']},
            's005': {'assets': ['ludvig', 'blodstrupmoen']}
        }

        # result after merging in new data
        expect = {
            'ludvig': {
                'groom': {'shots': {'s001': (2, True), 's002': (666, True), 's005': (1, True)}, 'frustum': True},
                'cloth': {'shots': {'s001': (2, True), 's002': (777, True), 's005': (1, True)}, 'frustum': False}
            },

            'blodstrupmoen': {
                'groom': {'shots': {'s005': (1, True)}, 'frustum': True},
                'cloth': {'shots': {'s005': (1, True)}, 'frustum': True}
            }
        }

        result = cfxdata.merge_qcache_into_qshot(new_qcache_data, qshot_data)
        self._assert_dict_equal('inject_qcache', result, expect)
        self.assertEqual(result, expect)


    def test_inject_qcache2(self):
        qshot_data = {
             'ludvig': {
                 'groom': {'shots': {'s001': (78, True), 's002': (666, True)}, 'frustum': 939393},
                 'cloth': {'shots': {'s001': (78, True), 's002': (777, True)}, 'frustum': 939393},
             }
        }

        new_qcache_data = {
            's001': {'assets': []},
            's002': {'assets': ['ludvig']}
        }

        # result after merging in new data
        expect = {
            'ludvig': {
                'groom': {'shots': {'s001': (78, False), 's002': (666, True)}, 'frustum': 939393},
                'cloth': {'shots': {'s001': (78, False), 's002': (777, True)}, 'frustum': 939393}
            }
        }

        result = cfxdata.merge_qcache_into_qshot(new_qcache_data, qshot_data)
        self._assert_dict_equal('inject_qcache', result, expect)
        self.assertEqual(result, expect)


    def test_qshot_to_houdini(self):
        qshot_data = {
            'ludvig': {'groom': {'shots': {'s001': (1, True), 's003': (1, False), 's004': (1, False)}, 'frustum': True},
                       'cloth': {'shots': {'s001': (2, True), 's003': (0, False), 's004': (1, False)}, 'frustum': False}},
            'reodor': {'groom': {'shots': {'s002': (2, True), 's004': (1, True)}, 'frustum': True},
                       'cloth': {'shots': {'s002': (1, True), 's004': (1, True)}, 'frustum': True}},
            'solan': {'groom':  {'shots': {'s002': (1, True), 's004': (1, True)}, 'frustum': True},
                      'cloth':  {'shots': {'s002': (1, True), 's004': (1, True)}, 'frustum': True}},
        }

        expected_houdini_result = {
            's001': {'ludvig': {'cloth': 2, 'cloth_frustum': False, 'groom': 1, 'groom_frustum': True}},
            's002': {'reodor': {'cloth': 1, 'cloth_frustum': True,  'groom': 2, 'groom_frustum': True},
                     'solan':  {'cloth': 1, 'cloth_frustum': True,  'groom': 1, 'groom_frustum': True}},
            's004': {'reodor': {'cloth': 1, 'cloth_frustum': True,  'groom': 1, 'groom_frustum': True},
                     'solan':  {'cloth': 1, 'cloth_frustum': True,  'groom': 1, 'groom_frustum': True}}
        }

        result = cfxdata.qshot_to_houdini(qshot_data)
        self._assert_dict_equal('qshot_to_houdini', result, expected_houdini_result)
        self.assertEqual(result, expected_houdini_result)


    def test_houdini_to_qshot(self):
        houdini_data = {
            's001': {'ludvig': {'cloth': 2, 'cloth_frustum': False, 'groom': 1, 'groom_frustum': True}},
            's002': {'reodor': {'cloth': 1, 'cloth_frustum': True,  'groom': 2, 'groom_frustum': True},
                     'solan':  {'cloth': 1, 'cloth_frustum': True,  'groom': 1, 'groom_frustum': True}},
            's004': {'reodor': {'cloth': 1, 'cloth_frustum': True,  'groom': 1, 'groom_frustum': True},
                     'solan':  {'cloth': 1, 'cloth_frustum': True,  'groom': 1, 'groom_frustum': True}}
        }

        expected_qshot_result = {
            'ludvig': {'groom': {'shots': {'s001': (1, True)}, 'frustum': True},
                       'cloth': {'shots': {'s001': (2, True)}, 'frustum': False},
            },
            'reodor': {'groom': {'shots': {'s002': (2, True), 's004': (1, True)}, 'frustum': True},
                       'cloth': {'shots': {'s002': (1, True), 's004': (1, True)}, 'frustum': True}},
            'solan':  {'groom': {'shots': {'s002': (1, True), 's004': (1, True)}, 'frustum': True},
                       'cloth': {'shots': {'s002': (1, True), 's004': (1, True)}, 'frustum': True}},
        }

        result = cfxdata.houdini_to_qshot(houdini_data)
        self._assert_dict_equal('houdini_to_qshot', result, expected_qshot_result)
        self.assertEqual(result, expected_qshot_result)

    def _assert_dict_equal(self, test, result, expect, path="root"):
        wrongness = False
        for key in result:
            if key not in expect:
                print(f"{test}: Unexpected key '{key}' found in result for '{path}'")
                wrongness = True

            elif isinstance(result[key], dict) and isinstance(expect[key], dict):
                recurse = self._assert_dict_equal(
                    test, result[key], expect[key], path=f"{path}.{key}"
                )
                if recurse:
                    wrongness = True
            elif result[key] != expect[key]:
                print(
                    f"{test}: Diff found at {path}.{key}:\n"
                    f"result[{key}] = {result[key]}\n"
                    f"expect[{key}] = {expect[key]}"
                )
                wrongness = True

        for key in expect:
            if key not in result:
                print(f"{test}: Expected key '{key}' missing for '{path}'")
                wrongness = True
        if wrongness:
            raise AssertionError('Wrongness in qshot data formatting')
        return wrongness

if __name__ == '__main__':
    unittest.main()
