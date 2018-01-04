Cookbook
**************************

Her are a few quick tutorials and exmples showing how to create a Qshot
project, and add assets, sequences, shots etc. You should read the **Database Model**
tutorial first. Knowing a litttle bit about databases in general and SqlAlchemy in particular helps too.

The following examples *mostly* use Qshot's SqlAlchemy classes.
The Qshot API - which provides a more high level and user riendly interface to the database, only supports creating some entity types.


Using SqlLite for testing
=========================

.. WARNING::
   If you dont't read the following, you may DESTROY Qshot. Seriously. So please read it:

When using the model, by default, you are interacting directly with Qshot's official database. So any mistake you make while learning how to use SqlALchemy and Qshot could potentially lead to a lot of data being overwritten!

The simplest way to avoid this is to use SqLite while trying out the examples
in this tutorial. An SqLite database simply exists in memory while the script
is running. The next time you run the script, an empty new database will be
created.::

To switch from MySQL to SqLite, simply include the following at the beginning of your script - before you import any other Qshot modules: ::

  import qshot
  qshot.database_config.init(sqlite=True)

To use a local version of the MySql database, hack the ``_qshot_bootstrap.DatabaseConfig`` class.


Creating a new project
=========================

When creating a new project, we only need to specify the *name* and/or the *code*.

  * ``Project.name`` is a human readable string. There are no restrictions on how this may be formatted.
  * ``Project.code`` is used internally by Qshot. It must be lower case, and may only contain ascii letters, underscores and digits.

If you only pass a single string as argument to ``create``, Qshot will set that
as the project's name, and convert the string into a properly formatted code. ::

 >>> import os
 >>> import qshot
 >>> qshot.database_config.init(sqlite=True)
 >>> from qshot import api
 >>> import qshot.sql.model as m
 sqlite:///:memory:

Create a user: ::

  >>> username = os.getenv('USER', os.getenv('USERNAME'))
  >>> usr = api.user.create(firstname='Billy',
  ...                       lastname='Boing',
  ...                       shortname=username)
  >>> usr
  User(code='Jo', id=1)

And then the project: ::

  >>> project = m.Project(code='movie',
  ...                     name=u'My Movie',
  ...                     project_type='Feature Film')
  >>> project.add_to_session(commit=True)
  >>> project
  Project(name='My Movie', code='movie', id=1)

You can keep modifying all properties on the project instance after it's been created.
Just don't forget to call ``commit()`` on it at some point: ::

  >>> project.technique = '3d'
  >>> project.fps = 24
  >>> project.commit()

Note the call to ``add_to_session()`` for each new entity that is created,
and the call to ``commit()`` at the end. at the end. No data is written to
the database on any table class until you call ``commit()``, and only entity
instances that have been added to the session are actually committed. So try
not to forget.

Project root folder
-------------------

You really really should set the *root_dir* value when creating a project. ::

   project.root_dir= 'N:/my_project'
   project.commit()

Qshot has an extensive path template system, which uses the project's root folder
a lot. If *root_dir* isn't set, you won't be able to get the correct path to folders and shit.


Adding Assets
-------------------

Let's create a few assets and assign them to the project

>>> billy = api.asset.create(code='billy', type='Char', project=project)
>>> billy
Asset(code='billy', id=1)
>>> bobby = api.asset.create(code='bobby', type='Char', project=project)
>>> larry = api.asset.create(code='larry', type='Char', project=project)
>>> house = api.asset.create('house', type='Set', project=project)
>>> thing = api.asset.create('thing', type='Prop', project=project)

Each asset has a link to the project, and the project has a link to all
assets belonging to it: ::

  >>> thing
  Asset(code='thing', id=5)
  >>> thing.project
  Project(name='My Movie', code='movie', id=1)
  >>> thing.project_id
  1
  >>> project.assets
  [Asset(code='billy', id=1),
   Asset(code='bobby', id=2),
   Asset(code='larry', id=3),
   Asset(code='house', id=4),
   Asset(code='thing', id=5)]

Create Tasks
-------------------
::

  >>> from qshot.config_tasks import get_steps
  >>> steps = get_steps('Asset', project.code)
  >>> steps
  [design, model, look, shapes, rig]
  ...
  >>> for asset in (billy, bobby, larry, house, thing):
  ... 	for step in steps:
  ... 		api.task.create(asset, step=step, status='wtg')
  >>> billy.tasks
  [Task(code='billy_design', id=1),
   Task(code='billy_model', id=2),
   Task(code='billy_look', id=3),
   Task(code='billy_shapes', id=4),
   Task(code='billy_rig', id=5)]


Examples
=========================

Bunch of examples, yo



Create Sequence from EDL
------------------------
::

    from qshot import Path
    import datetime as dt
    from qshot.edl.EDL import EditList
    import qshot.gui.thumbnail.filmstrip as filmstrip


    SEQNAME   = 'q005.0'
    VERSION_NAME   = 'v001'
    STEP = 'animatic2'
    EDL       = "N:/solan2/editorial/publish/edl/%s_%s.edl" % (SEQNAME, VERSION_NAME)
    ROOT      = 'N:/solan2'
    IMSEQ_PATH= "editorial/animatic/{0}/{1}/{1}_%04d.%s".format(STEP, SEQNAME)
    IMSEQ_DEST= "editorial/animatic/{step}/{seqname}/{code}/{code}.%05d.%s"
    AUDIO     = "N:/solan2/editorial/sequences/%s/audio/%s_%s.wav" % (SEQNAME, SEQNAME, 'v001')

    from qshot.sql.model import Project, Sequence, Shot, Version
    PROJECT = Project.find_one(Project.code=='solan2')
    SEQUENCE = Sequence.find_one(Sequence.project==PROJECT,
                                 Sequence.code==SEQNAME)

    cuts = EditList(EDL)
    VERSIONS = []
    SHOTS = []
    for i, c in enumerate(cuts):
        code = '%s_s%03d.0' % (SEQNAME, (i+1))
        version = 'v001'

        shot_args = {
           'code': code,
           'project': PROJECT,
           'sequence': SEQUENCE,
           'cut_in': c.edit_in.frame,
           'cut_out': c.edit_out.frame-1,
           'edit_in': c.edit_in.frame,
           'edit_out': c.edit_out.frame-1,
           'audio': AUDIO,
           'audio_offset': c.edit_in.frame
        }
        SHOT = Shot(**shot_args)
        SHOT.add_to_session()

        for i in range(c.edit_in.frame, c.edit_out.frame):
            source = Path(ROOT, IMSEQ_PATH % (i, 'jpg'))
            dest = IMSEQ_DEST.format(step=STEP, seqname=SEQNAME, code=code)
            dest_path =  ROOT + '/' + dest % (i, 'jpg')
            source.copy(dest_path)

        VERSION = Version(code = '%s_animatic2_%s' % (code, VERSION_NAME),
                          name          = VERSION_NAME,
                          layer         = 'main',
                          master        = True,
                          source_in     = c.edit_in.frame,
                          source_out    = c.edit_out.frame-1,
                          length        = c.edit_length,
                          path_root     = ROOT,
                          path_base     = dest,
                          step          = 'animatic2',
                          shot          = SHOT,
                          sequence      = SEQUENCE,
                          project       = PROJECT,
                          audio         = AUDIO,
                          audio_offset = c.edit_in.frame)
        VERSION.add_to_session()
        SHOTS.append(SHOT)

    Project.commit()

    submit_shots = []
    for s in SHOTS:
        filmstrip.do_filmstrip_lalala('solan2', True, s.versions, True)
        submit_shots.append({
            'audio_offset_frames': s.audio_offset,
            'audio':          s.audio,
            'cut_in':         s.cut_in,
            'cut_out':        s.cut_out,
            'edit_out':       s.edit_out,
            'cut_out':        s.cut_out,
            'image_sequence': s.versions[0].pathXX(),
            'output_dir':     'N:/solan2/editorial/sequences/%s/shots/animatic2'  % SEQNAME,
            'output_name':    '%s_animatic2.mov' % s.code})

    from qshot.apps.export_movie.export import ExportMovies

    ex = ExportMovies(**{
                 'individual_files': True,
                 'rv_max_height':    720,
                 'rv_max_width':     1280,
                 'rv_outfps':        24,
                 'rv_outgamma':      0.8,
                 'rv_quality':       0.9,
                 'rv_rthreads':      6,
                 'sequence_filename':'',
                 'sequence_path':    '',
                 'shots':            submit_shots})
    ex.submit()