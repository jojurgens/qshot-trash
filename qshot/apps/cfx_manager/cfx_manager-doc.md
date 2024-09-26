
### CFX Manager

Happy gui for deciding CFX levels for groom and cloth on each shot in a sequence.
The different levels are

  - 0: No CFX
  - 1: Minimal CFX
  - 2: Full blast balooba

Launch by running `qshot\apps\cfx_manager\main.py`in Python 3.
Python 2 can go to Hell.

### App

The main `CFxManager` app class owns the gui, and handles readiung and writing data.

**`load_sequence()`**:
   - Loads the shot data from `qcache` using `cfx_reader.read_qcache_assetlists`.
   - Converts the `qcache` format into the `qshot` format, which is used by the GUI.
   - The converted data is passed to the gui by `app.window.populate()`.

**`write()`**:
   - Converts the gui data to a Houdini-compatible format
     using `cfx_data.qshot_to_houdini()`.
   - Henrik does his thing with teh data

### Gui


*  **`Dialog`**:

  Main widget containing the table and a sequence browser - with buttons for
  'Save', 'Write' and 'Cancel'.

* **`HappyTable`** (`QTableWidget`):

  A `QTableWidget` displaying assets, frustum checks, batch buttons,
 and shot buttons for each shot in the sequence.

* `ShotButton`

   A button that cycles between three states representing different
   CFX levels for each shot.


## Data Flow

**TLDR**
1. `read_qcache_assetlists()` extracts namespaces for characters used
    in each shot by reading each shot's *.qcache* file.
   (For example )
2. `qcache_to_qshot()` transforms the raw QCache` data into
    a format suitable for the GUI.
3.  The user edits the data in the GUI.
4.  When the user presses "Write", the GUI data is converted
    to a format Houdini can process.

### QCache data
`qshot.apps.cfs_manager.reader.read_qcache_assetlists()` extracts data
from the `*.qcache` files in each shot's *qcache* (for example ) . It
extracts a list of namespaces for any character assets found in each shot.
The resulting data looks something like this:

```python
{
      's001.0': {'assets': ['ludvig']},
      's002.0': {'assets': ['reodor', 'solan']},
      's003.0': {'assets': ['reodor', 'ludvig']},
      's004.0': {'assets': ['reodor', 'ludvig', 'solan']},
  }
```

### Qshot data
`qshot.apps.cfs_manager.qcache_to_qshot()` then transforms the raw
`qcache` data into the format required by the gui. This is a nested dict
representing assets and their per-shot settings for `groom` and `cloth`.

- **Asset Name** (str): Asset name.
  - **groom** (dict):
    - **shots** (dict): Keys are shot names, values are `(value, enabled)` tuples.
      - `value` (int): Represents cfx state (0, 1 or 2).
      - `enabled` (bool): Shot active or not.
    - **frustum** (bool): Frustum status for grooming - one setting for entire sequence.
  - **cloth** (dict): Same structure as **groom**.

Not fully implemented: The `enabled` state on each shot is used when a previously seen asset
is no longer present in a shot's cache data. This is used in order to perserve
the chosen CFX vakues - in case the asset is just temporarily missing in the
latest cache and will be back in action when the animator gets his shit together.

The result looks something like...

```python
{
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
```

### Houdini data
When the user presses the "Write" button, the GUI data is converted to a
format that Houdini can process:

```python
{
    's001': {'ludvig': {'cloth': 2, 'cloth_frustum': False, 'groom': 1, 'groom_frustum': True}},
    's002': {'reodor': {'cloth': 1, 'cloth_frustum': True,  'groom': 2, 'groom_frustum': True},
             'solan':  {'cloth': 1, 'cloth_frustum': True,  'groom': 1, 'groom_frustum': True}},
    's004': {'reodor': {'cloth': 1, 'cloth_frustum': True,  'groom': 1, 'groom_frustum': True},
             'solan':  {'cloth': 1, 'cloth_frustum': True,  'groom': 1, 'groom_frustum': True}}
}
```
Henrik will explain from this point on...