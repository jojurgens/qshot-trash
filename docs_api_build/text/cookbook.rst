Cookbook
**************************

Creating a new project
=========================

When creating a new project, we only need to specify the *name* and/or  the *code*.

  * ``Project.name`` is a human readable string. There are no restrictions on how this may be formatted.
  * ``Project.code`` is used internally by qShot. It must be lower case, and may only contain ascii letters, underscores and digits.

If you only pass a single string as argument to ``create``, qShot will set that as the project's name, and convert the string into a properly formatted code. ::

   >>> import qshot.api.all as api
   >>> project = api.project.create('My Prøject')
   >>> project 
   Project(name='My Prøject', code='my_project', id=897)

When you create anything with the api, it is saved to the database automatically. The returned ``Project`` object is an SqlAlchemy object that represents a single record in the database - in this case the Project table. It has many more attributes (database columns), which you can set directly: ::

   >>> project.type = 'feature_film'
   >>> project.technique = 'stop_motion'
   >>> project.due_date = '2040-04-07'
   >>> project.commit()
   
Note the call to ``project.commit()`` at the end. No data is written to the database on any table class until you call ``commit()``

You can pass any of the attributes on *Project* when you call ``create()``: ::
 
   project = api.project.create(code = 'myProject', 
                                code = 'My Project', 
                                type = 'feature_film',
                                technique = 'stop_motiion')

Project root folder
-------------------

You really really should set the *root_dir* value when creating a project. ::

   project.root_dir= 'N:/my_project'
   project.commit()

qShot has an extensive path template system, which uses the project's root folder a lot. If *root_dir* isn't set, you won't be able to get the correct path to folders and shit.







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