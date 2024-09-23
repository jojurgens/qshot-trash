"""

### QShot Data Format Specifications

#### Overview:
The QShot data is structured as a nested dict, representing assets and their shot-related
information for two steps: `groom` and `cloth`. This is initially extracted from the QCache
files on disk, then stored in Qshot.  The primary keys are asset names, and each asset
contains shot information for both `groom` and `cloth` steps.

#### Data Structure:

- **Asset Name** (str): Top-level key representing the asset name (e.g., 'ludvig').
  - **groom** (dict): Stores information about shots related to grooming.
    - **shots** (dict): Contains shot names as keys, with values as tuples.
      - Shot name (e.g., 's001')
      - Tuple: `(value, enabled)`
        - `value` (int): Some integer representing shot data (commonly set to `1`).
        - `enabled` (bool): Whether the shot is enabled (`True`) or disabled (`False`).
    - **frustum** (bool): Whether the frustum is active for the `groom` step.
  - **cloth** (dict): Stores information about shots related to clothing simulation.
    - **shots** (dict): Same structure as `groom['shots']`.
    - **frustum** (bool): Whether the frustum is active for the `cloth` step.

#### Example:

```python
{
    'ludvig': {
        'groom': {
            'shots': {
                's001': (1, True),
                's002': (1, False)
            },
            'frustum': True
        },
        'cloth': {
            'shots': {
                's001': (1, True),
                's002': (1, False)
            },
            'frustum': False
        }
    },
    'reodor': {
        'groom': {
            'shots': {
                's003': (1, True)
            },
            'frustum': True
        },
        'cloth': {
            'shots': {
                's003': (1, True)
            },
            'frustum': True
        }
    }
}
```

#### Key Points:
1. **Consistency Between Groom and Cloth**:
   - Shot names in both `groom` and `cloth` must be identical for each asset.
   - Enabled states for a shot in both `groom` and `cloth` must also be identical (checked during validation).

2. **Frustum**:
   - The `frustum` key is a boolean indicating whether frustum culling is active for a given step.
   - Each step (`groom` and `cloth`) has its own `frustum` status.

3. **Validation**:
   - Shots in both `groom` and `cloth` for the same asset must have matching enabled states.
   - The shot names must match between `groom` and `cloth` for consistency.

This format ensures that the data can be easily converted between asset-focused (`qshot` format) and shot-focused formats (Houdini), while maintaining clear relationships between assets, shots, and frustum settings.
"""

from copy import deepcopy
import pprint



def qcache_to_qshot(qcache_data):
    """
    Converts QCache data to the GUI format.

    Args:
        qcache_data (dict): Data in QCache format.

    Returns:
        dict: Data converted to GUI format, with shots initialized as (value, True).

    Example:
        >>> qcache_data = {'s001.0': {'assets': ['ludvig']}}
        >>> qcache_to_qshot(qcache_data)
        {'ludvig': {'groom': {'shots': {'s001': (1, True)}, 'frustum': True}, 'cloth': {'shots': {}, 'frustum': True}}}
    """
    gui_data = {}

    for shot, shot_data in qcache_data.items():
        shot_name = shot.split('.')[0]
        for asset in shot_data.get('assets', []):
            asset_entry = gui_data.setdefault(
                asset, {
                    'groom': {'shots': {}, 'frustum': True},
                    'cloth': {'shots': {}, 'frustum': True},
                }
            )
            asset_entry['groom']['shots'][shot_name] = (1, True)
            asset_entry['cloth']['shots'][shot_name] = (1, True)

    _validate_qshot_data(gui_data)
    return gui_data



def qshot_to_houdini(data, shotnames=None, discard_disabled=True):
    """
    Converts asset-focused GUI data to shot-focused Houdini data.
    """
    _validate_qshot_data(data)

    target_structure = {}

    if shotnames is None:
        shotnames = set()
        for asset_data in data.values():
            for step_data in asset_data.values():
                shotnames.update(step_data.get('shots', {}).keys())
        shotnames = sorted(shotnames)

    for shot in shotnames:
        for asset, asset_data in data.items():
            for step, step_data in asset_data.items():
                shot_entry = step_data.get('shots', {}).get(shot)
                if shot_entry:
                    value, enabled = shot_entry
                    if discard_disabled and not enabled:
                        continue
                    frustum = step_data.get('frustum', True)
                    target_structure.setdefault(shot, {}).setdefault(asset, {})[step] = {}
                    target_structure[shot][asset][step] = value
                    target_structure[shot][asset][step + '_frustum'] = frustum
                    if not discard_disabled:
                        target_structure[shot][asset]['enabled'] = enabled

    return target_structure

def houdini_to_qshot(data):
    """
    Converts shot-focused Houdini data to asset-focused GUI data.
    """
    qshot_data = {}

    for shot, shot_data in data.items():
        for asset, asset_data in shot_data.items():
            for step, value in asset_data.items():
                if '_frustum' in step:
                    continue
                frustum = asset_data.get(step + '_frustum', True)
                enabled = asset_data.get('enabled', True)

                qshot_data.setdefault(asset, {}).setdefault(step, {}).setdefault('shots', {})[shot] = (value, enabled)
                qshot_data[asset][step]['frustum'] = frustum

    _validate_qshot_data(qshot_data)
    return qshot_data


def _validate_qshot_data(existing_qshot):
    """
    Validates the given qshot data ensuring that shots present in both 'groom' and 'cloth' steps
    have the same enabled state. Also checks if the shot names match between steps for consistency.

    Args:
        existing_qshot (dict): The qshot data to be validated.

    Raises:
        AssertionError: If shots in 'groom' and 'cloth' have different enabled states
                        or if the shot names between 'groom' and 'cloth' steps are inconsistent.
    """
    for asset, data in existing_qshot.items():
        groom_shots = set(data['groom']['shots'].keys()) if 'groom' in data else set()
        cloth_shots = set(data['cloth']['shots'].keys()) if 'cloth' in data else set()

        common_shots = groom_shots.intersection(cloth_shots)
        for shot in common_shots:
            assert data['groom']['shots'][shot][1] == data['cloth']['shots'][shot][1], (
                f"Inconsistent shot enabled state for shot {shot} in asset {asset}'"
                f" - cloth and groom should always have the same value"
            )

        # Ensure that there are no mismatched shots between groom and cloth
        assert groom_shots == cloth_shots, \
            f"Mismatched shots between 'groom' and 'cloth' in asset {asset}: {groom_shots ^ cloth_shots}"


def merge_qcache_into_qshot(new_qcache_data, qshot_data):
    """
    Merges new QCache data into existing QShot data structure, updating shots and enabling/disabling assets as needed.

    Args:
        qshot_data (dict): The existing QShot data.
        new_qcache_data (dict): The new QCache data.

    Returns:
        dict: Updated QShot data.
    """
    # Track shots from the new QCache data
    new_shots = {shot.split('.')[0]: shot_data for shot, shot_data in new_qcache_data.items()}

    # Update existing assets and shots in qshot_data
    for asset, asset_data in qshot_data.items():
        for step, step_data in asset_data.items():
            for shot, (value, enabled) in step_data['shots'].items():
                if shot in new_shots:
                    if asset in new_shots[shot]['assets']:
                        # If asset is in new shot, enable it if previously disabled
                        step_data['shots'][shot] = (value, True)
                    else:
                        # If asset is missing in the new shot, disable it
                        step_data['shots'][shot] = (value, False)

            # Add new shots that were not in the original qshot_data
            for shot, shot_data in new_shots.items():
                if asset in shot_data['assets'] and shot not in step_data['shots']:
                    step_data['shots'][shot] = (1, True)

    # Add new assets from the new QCache data
    for shot, shot_data in new_qcache_data.items():
        for asset in shot_data['assets']:
            if asset not in qshot_data:
                qshot_data[asset] = {
                    'groom': {'shots': {shot.split('.')[0]: (1, True)}, 'frustum': True},
                    'cloth': {'shots': {shot.split('.')[0]: (1, True)}, 'frustum': True},
                }

    return qshot_data


import unittest

class TestDataConversion(unittest.TestCase):

    def test_qcache_to_qshot(self):
        qcache_data = {
            's001.0': {'assets': ['ludvig']},
            's002.0': {'assets': ['reodor', 'solan']},
            's003.0': {'assets': ['reodor', 'ludvig']},
            's004.0': {'assets': ['reodor', 'ludvig', 'solan']},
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

        result = qcache_to_qshot(qcache_data)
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

        result = merge_qcache_into_qshot(new_qcache_data, qshot_data)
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

        result = merge_qcache_into_qshot(new_qcache_data, qshot_data)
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

        result = qshot_to_houdini(qshot_data)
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

        result = houdini_to_qshot(houdini_data)
        self._assert_dict_equal('houdini_to_qshot', result, expected_qshot_result)
        self.assertEqual(result, expected_qshot_result)

    def _assert_dict_equal(self, test, result, expect, path="root"):
        wrongness = False
        for key in result:
            if key not in expect:
                print(f"{test}: Key {key} missing in expect at {path}")
                wrongness = True

            if isinstance(result[key], dict) and isinstance(expect[key], dict):
                recurse = self._assert_dict_equal(
                    test, result[key], expect[key], path=f"{path}.{key}"
                )
                if recurse:
                    wrongness = True
            else:
                if result[key] != expect[key]:
                    print(
                        f"{test}: Diff found at {path}.{key}:\n"
                        f"result[{key}] = {result[key]}\n"
                        f"expect[{key}] = {expect[key]}"
                    )
                    wrongness = True

        for key in expect:
            if key not in result:
                print(f"{test}: Key {key} missing in result at {path}")
                wrongness = True
        if wrongness:
            raise AssertionError('wrongness in qshot data formatting')
        return wrongness

if __name__ == '__main__':
    unittest.main()