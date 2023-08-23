from __future__ import absolute_import
from .readers import shot_fetch_assets, shot_fetch_slates, get_seqnames, get_stuff
from .task import find_tasks, fetch_linked_tasks
from .taskwork import _extract_taskwork_metadata
from .version import add_latest_version_to_shots, get_versions
from .version import LOAD_COLUMNS as VERSION_LOAD_COLUMNS
from .stuff import get_shots, _get_play_cut_items
from . import summaries

# Trying to figure out naming stnandards here...
"""
Query, find, fetch, get

* ``query``
   Performs an actual SqlAlchemy query.  Returns SqlAlchemy objects representing
   database rows (records)
* ``select``
   Similar to ``query`` but uses SqlAlchemy 2 ``select`` as opposed to SqlAlchemy 1x ``query/filter``
* ``find``
   Uses api to build an SqlAlchemy or raw SQL query.
   Returns api.Entity instances or dicts
* ``fetch``
   Requests more data on existing objects dicts or api.Entity instances that
   have previously been loaded from the database. Data returned from query is
   injected into the existing objects
* ``get`` or ``read``
  Uses cached data or performs api.find requests whatev
*``massage``
  waaat
"""