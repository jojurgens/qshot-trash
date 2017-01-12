TruckerTexas
**************************

.. contents::
    :local:

Read a csv exported from the Tripletex time logging system, and exctract
task, user and hours from it.

TruckerTexas
===============
This is the main class. Boom dah boom

** Methods:**

 * ``read()``
 * ``_make_summary() - private``
  
And some additional helper methods:

 * ``print_logentries()``
 * ``get_task()``
 * ``print_tasks()``
 * ``rows()``
 * ``shot_tasks()``
 * ``asset_tasks()``


TripleRow
============
The ``TripleRow`` class takes a single csv row and extracts all relevant information from it.

Since each row may contain hours logged on multiple tasks, a ``TripleRow`` may 
contain task entries for the same step, but for several different tasks on multiple entities:

The original TripleTex entries look like this: ::

    Aktivitet navn    ansatt      timer     kommentar
    ---------------   ----------  -------   ----------------------------------------
    SEQ: 01 Layout    Frode       7.5       q001.0
    SEQ: 01 Layout    Frode       5         q001.0,q002.0
    SEQ: 03 Anim      Frode       5.6       q002.0
    SEQ: 03 Anim      Frode       7         q001.0,q002.0,q003.0
    ---------------   ----------  -------   ----------------------------------------

We use the names of Tripletex tasks to figure out which rows should be matched
to Qshot tasks. The naming is *'{entity_type} {weight} {step}'* - for example
*'ASSET 01 model'* or *'SEQ: 03 anim'*. The artist then enters the name of the
asset or sequence worked on in the Tripletex task's comment field.

    >>> reader = TruckerTexas('elias', 
    ...                          'S:/schedule/tripletex_elias.csv',
    ...                          steps=['layout','block','anim'])
    >>> reader.logentries_resolved
    [<TripleRow(layout:q002.0 - Frode, 2016-05-26)>,
     <TripleRow(layout:q001.0,q002.0 - Frode, 2016-05-26)>,
     <TripleRow(anim:q002.0 - Frode, 2016-05-26)>,
     <TripleRow(anim:q001.0,q002.0,q003.0 - Frode, 2016-05-26)>]


    >>> reader.logentries_resolved[3].__dict__
    {'_critical_errors': [],
        '_entities': ['q002.0', 'q003.0'],
        '_entities_unresolved': ['q004.0'],
        '_entity_type': 'Sequence',
        '_hours': 3.75,
        '_step': 'anim',
        '_task_entries': [<TaskWithTimeLog>, <TaskWithTimeLog>],
        '_tasks': [{'code': 'q002.0_anim', 'id': 65260L, 'link_type': 'Sequence', 'step': 'anim'},
                   {'code': 'q003.0_anim', 'id': 65261L, 'link_type': 'Sequence', 'step': 'anim'}],
        '_user': {'employee_id': 16,
                  'id': 45,
                  'shortname': 'Frode'},
        'aktivitet navn': 'SEQUENCE: 02 Anim',
        'ansatt': 'Frode Mohrsen',
        'ansattnummer': 16,
        'dato': '2016-05-26',
        'kommentar': 'q002.0,q003.0,q004.0',
        'timer': 7.5,
        'uke': 21,
        <...>}

Those csv rows that are resolved, and whose step is included in the
``step`` argument, are added to ``TruckerTexas.logentries_resolved``.
Each of these are instances of ``TripleRow``. ::

Most of the parsing and resolving - to connect the csv data to the relevant Qshot tasks, 
is done by ``TripleRow``. 

parse_comment()
----------------

  * First clean up commas - they're used as separators, but users may
    accidentally use commas for decimals instead of dot.
  * Split comment by comma, then look for entries with or without hours specified
    For example 'seq1,seq2' - or 'seq1:1, seq2:3' - and so on
  * Hook up tasks

set_row_step_etype()
---------------------
Blarggghh

``set_hours()``
-------------------
For entities that have no hours entered in the coment, decide average
by first subtracting hours entered on any other entities in comment,
then divide the remaining task hours by number of entities without
hours in comment

set_user()
-------------------
All Qvisten employees have an id number that is used in Tripletex,
and is added to the user record in Qshot as well.


TaskWithTimeLog
===============
For each ``TripleRow``, we create *any number of* ``TaskWithTimeLog``
instances. Each ``TaskWithTimeLog`` represents one Qshot task. Again, each
``TripleRow`` may contain multiple entities, so if a ``TripleRow``
for the step *model* refers to three assets, we create three separate
``TaskWithTimeLog`` instances.

Since the artists usually work on one task for several days, there will be
multiple ``TaskWithTimeLog`` instances per task - one for each day.::


  {'_critical_errors': [],
   '_curent_value_remaining': None,
   '_curent_value_worked': 1.13,
   '_timelog_entry': <TripleRow(bunny_model - Steven, 2016-09-07) at 0x6039870>,
   '_user': {'code': u'Steven_Elvesaeter', 'employee_id': 9L, 'id': 249, 'shortname': u'Steven'},
   'code': u'bunny_model',
   'date': '2016-09-07',
   'entity': 'duppe',
   'entity_type': 'Asset',
   'hours': 7.0,
   'id': 61994L,
   'link_type': u'Asset',
   'step': 'look'}

Instances of this class are created by ``TruckerTexas.read()``. This is
done to each member of ``TruckerTexas.logentries_resolved``

**Todo: this is probably what we'll use for Sql records.** 

Sum hours
=========
The last step when reading the TripperFlex csv is to sum up the complete number of hours worked on each
task. This is set on ``TruckerTexas.tasks``, where each entry contains
the data that will be saved to one task in Qshot. It looks more or less
like this: ::

    {'code': 'q003.0_anim',
        'id': 65261L,
        'link_type': 'Sequence',
        'step': 'anim',
        'metadata': {'days': [{'date': '2016-05-26',
                              'hours': 3.75,
                              'text': '2016-05-26 - Frode: 3.8 hours',
                              'user': 'Frode'}],
        'summary': [{'actual_days': 1,
                     'days': 0.5,
                     'end': '2016-05-26',
                     'start': '2016-05-26',
                     'user': 'Frode'}],
        'text': ['2016-05-26 - Frode: 3.8 hours'],
        'total_hours': 3.75,
        'users': {'Frode': {'days': [{'date': '2016-05-26',
                  'hours': 3.75,
                  'text': '2016-05-26 - Frode: 3.8 hours',
                  'user': 'Frode'}],
        'text': [],
        'total_hours': 3.75}}}


Update Qshot
============

    * Extract the relevant Tripletex entry for each shot's sequence. Each
      entry shows all the hours worked and all the artists for each step on
      the sequence, and is formatted like this:
    
    * Note that we will set the *same* values for each step's task on all
      shots in the sequence - since we're tracking work on a sequence by
      sequence basis, while the actual tasks are on a shot by shot basis. We
      should support both sequence based and shot-based workflows at some
      point in the future
