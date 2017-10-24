.. |edlDiff| replace:: :mod:`Qshot.edl.edlDiff`
.. |update| replace:: :mod:`Qshot.edl.update`
.. |exportShotGun| replace:: :mod:`Qshot.q.tools.exportData_shotgun`


EDL
*****

Qshot provides a number of tools for converting data from EDLs into sequence and shots with timecode.

.. contents::
    :local:




Cut
==============================

Not sure where this belongs

===============  =========   ====================================================
**Column Name**  **Type**    Description
===============  =========   ====================================================
shot_id          int         Link to parent shot
shotname         str         Name of parent shot
cut_in           frame       The cut in frame of the source footage (first timecode in edl)
cut_out          frame       The cut out frame of the source footage (second timecode in edl)
cut_length       int         Length of cut in edit, including fades and excluding head/tail
seq_in           frame       Sequnce in
seq_out          frame       Sequnce out
reel_in          frame       Reel (Premiere/FCP) sequence
reel_out         frame       Cocksucker whore
movie_in         frame
movie_out        frame
source_in        frame
source_out       frame
source_length    int
head             frame
tail             frame
fade_in          frame
fade_out         frame
overlap          bool
audio            str
audio_offset     int
fps              int
edl              str
master           bool
===============  =========   ====================================================





Introduction
===================

An edit decision list - or EDL - is a way of representing a film or video edit. It contains an ordered list of reel and timecode data representing where each video clip can be obtained in order to conform the final cut. It is the most widely supported way of transferring editing information between different editing programs.

EDLs only contain a limited amount of information compared to other formats such as FinalCut XML. The latter includes information that's not available in EDLs, such as footage file paths, non linear blending and speed changes, and what clips are used in what tracks. While FinalCut Xml is a lot more useful in a lot of cases, EDL is the most universal format, and is enough for our purposes.

The Qshot EDL module supports Final Cut and Adobe Premiere, and should work with Avid as well.


The Structure of an EDL
--------------------------

The most important columns are the timecode columns.

* The source timecode IN column is the in-point of the shot on the master source reels.
* Source timecode OUT is the out-point on master source reels.
* Edit timecode IN is the in-point in your edit sequence followed by the out-point in the edit.

.. image:: ../../images/EDL01.jpg

Above is an EDL exported from Final Cut Pro*

* The first column is an auto-numbered column that tracks the edit number... known as events.
* The Reel Number column is the master source reel that the shot is pulled from.

.. note ::
  The maximum length of the Reel number in Final Cut is 8 digits. It is VERY IMPORTANT when onlining that the reel numbers are kept small and unique. If you have duplicated reel numbers, you'll have a lot of trouble if you have duplicate timecodes as well.

* The first of the middle two columns represents the kind of edit: video or audio.
* The second is the type of edit or transition: cut, dissolve or other. EDLs only support a limited number of transitions, so you can't be certain that all effects that you apply will come across.

A speed change or motion effect will look like this:

.. image:: ../../images/EDL02.jpg


A dissolve looks like this:

.. image:: ../../images/EDL03.jpg

.. warning ::
   Make sure you *always* get a video of the animatic/edit with the timecode burned into the image, and *always* provide another one of the final movie to the online facility.

For more than you'd ever want to know about EDLs, see `Guide to EDL management : Cleaning, Tracing and EDL Compatibilities. <http://www.edlmax.com/EdlMaxHelp/Edl/maxguide.html1>`_

The above section has been adapted from http://www.scottsimmons.tv/blog/2006/10/12/how-to-read-an-edl and http://en.wikipedia.org/wiki/Edit_decision_list.



API
====

Here's an overview of the Python modules that make up Qshot's EDL package. For detailed documentation of classes and methods, see each module's API doumentation:

* :mod:`Qshot.core.edl.parse`
* :mod:`Qshot.core.edl.timecode`
* :mod:`Qshot.core.edl.update`
* :mod:`Qshot.core.edl.util`


Parsing EDLs
--------------------------

The |EditList| class reads an EDL and converts it to list of separate edits. Each edit is a |EditDecision| object, with in/out time codes and other data extracted from the edl.

.. warning ::
   Qshot defaults to 24 frames per seconds. For GODS SAKE remember to specify alternative frame rates when first instancing |EditList|.

Example
...................
::

   >>> edlFile = r'S:\scripts\jjScripts_beta\Qshot\unittests\testfiles\knerten_new.edl'
   >>> edl = EditList(edlFile)
   >>> for edit in edl[:3]:
   ...    print edit.lines[0]
   001  A004C003 V     C        16:58:14:15 16:58:20:15 10:00:23:23 10:00:29:23
   002  A004C003 V     C        16:58:22:10 16:58:26:08 10:00:31:18 10:00:35:16
   003  A110C060 V     C        16:28:31:19 16:28:37:05 10:00:49:16 10:00:55:02

   >>> edl[0].editIn, edl[0].editOut
   (u'10:00:23:23', u'10:00:29:23')

EditDecisions
.......................

For example, a cut that looks like this in the EDL: ::

  001  A004C003 V     C        16:58:14:15 16:58:20:15 10:00:23:23 10:00:29:23
  * FROM CLIP NAME:  A004_C003_05032N.MOV
  * COMMENT: 00200010
  FINAL CUT PRO REEL: A004_C003_05032N REPLACED BY: A004C003

Will be converted to this (abbreviated): ::

  {'comment': '00200010',
   'clipname': 'A004_C003_05032N.MOV',
   'edit_duration': 145,
   'source_duration': 144, # ARHHHRRRGGG!
   'editIn': u'10:00:23:23',
   'editOut': u'10:00:29:23',
   'edit_type': 2,
   'finalcut_reel': 'A004_C003_05032N',
   'key_fade': -1,
   'key_type': 0,
   'm2': None,
   'number': 1,
   'reel': 'a004c003',
   'replaced_by': 'A004C003',
   'sourceIn': u'16:58:14:15',
   'sourceOut': u'16:58:20:15',
   'transition_duration': 0,
   'transition_type': 0,
   'wipe_type': 0}


Each |EditDecision| object holds the following data:

=================== =========== ========================================================================
**Name**            **Type**    **Description**
comment             ``str``     Comment field from editing program.
custom_data         ``list``    Use for storing any data you want (blender strip for eg)
sg_edlclipname_     ``str``     Footage used in edit, including file extension, but no file path.
sg_edit_duration    ``int``     Length of edit in frames (out-in-1)
editIn              |TimeCode|  Beginning of the original event in the edited program
editOut             |TimeCode|  End of the original event in the edited program
edit_type           ``int``     Position of entry in edl line.
errors              ``list``
filename            ``str``
finalcut_reel       ``str``
from_clip_name      ``list``    Debug data
key_fade            ``bool``    true/false (default -1)
key_type            ``int``     Position of entry in edl line.
lines               ``list``    The lines of text that make up this edit in the edl.
m2                  ``int``     fps set by the m2 command.
number              ``int``     The edit's number in the edl.
reel                ``str``     Unique name for this 'file' but not filename, when BL signifies black.
replaced_by         ``str``
sourceIn            |TimeCode|  Where on the original recording the event begins
sourceOut           |TimeCode|  Where on the original recording the event ends
transition_duration ``int``     Default 0.
transition_type     ``int``     Position of entry in edl line.
wipe_type           ``int``     Position of entry in edl line.
=================== =========== ========================================================================


Technical terror
-----------------

Comments can appear at the beginning of the EDL file (header) or between the edit lines in the EDL. The first block of comments in the file is defined to be the header comments and they are associated with the EDL as a whole. Subsequent comments in the EDL file are associated with the first edit line that appears after them.

Edit Entries: ::

  <filename|tag>  <EditMode>  <TransitionType>
    [num]  [duration]  [sourceIn]  [sourceOut]  [editIn]  [editOut]

  * <filename|tag>: Filename or tag value.
    Filename can be for an MPEG file, Image file, or Image file template. Image
    file templates use the same pattern matching as for command line glob, and
    can be used to specify images to encode into MPEG. i.e.
    /usr/data/images/image*.jpg

  * <EditMode>:
    'V'  | 'A'  | 'VA' | 'B' | 'v' | 'a' | 'va' | 'b', which equals
    Video| Audio| Video_Audio edits
    (note B or b can be used in place of VA or va).

  * <TransitonType>:
    'C' | 'D'      | 'E'    | 'FI'   | 'FO'    | 'W' | 'c' | 'd' | 'e' | 'fi' | 'fo' | 'w'.
    Cut | Dissolve | Effect | FadeIn | FadeOut | Wipe.

  * [num]:
    if TransitionType = Wipe, then a wipe number must be given.
    At the moment only wipe 'W0' and 'W1' are supported.

  * [duration]:
    if the TransitionType is not equal to Cut, then an effect duration must be
    given. Duration is in frames.

  * [sourceIn]: Src in.
    If no sourceIn is given, then it defaults to the first frame of the video or the
    first frame in the image pattern. If sourceIn isn't specified, then sourceOut,
    editIn, editOut can't be specified.

  * [sourceOut]: Src out.
    If no sourceOut is given, then it defaults to the last frame of the video - or
    last image in the image pattern. if sourceOut isn't given, then editIn and editOut
    can't be specified.

  * [editIn]: Rec in.
    If no editIn is given, then it is calculated based on its position in the EDL
    and the length of its input.

  * [editOut]: Rec out.
    If no editOut is given, then it is calculated based on its position in the EDL
    and the length of its input. first frame of the video.


Timecodes
-------------------

The |TimeCode| objects are used for ``sourceIn``, ``sourceOut``, ``editIn`` and ``editOut``. They can be accesses as strings or ints and more.

Casting a ``TimeCode object to ``int`` returns the frame number. The conversion depends on the frame rate (default is 24)::

  >>> int(TimeCode('00:00:10:15'))
  255
  >>> int(TimeCode('00:00:10:15', 30))
  315

See the API documentation for more.





Solan example
===================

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


