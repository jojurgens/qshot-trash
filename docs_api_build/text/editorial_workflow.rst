

Working with EDLs
===============================

Importing EDLs
--------------------------------------------------------------------------------

Whikle you can create shots manually in qSHot, using the Add SHot button on each project's shot page - it is usually more efficient to do this automatcally based on the animatic. 

   
Importing from animatics
--------------------------------------------------------------------------------

Usually, the animatic's editing project will need a lot of cleaning before we can import it. The editor may have used storyboard drawings as source footage, with a single shot consisting of multiple drawings. This will show up in the EDL as individual cuts, and there is no way to tell which cut (storyboard drawing) belongs to which shot.

There are several ways of handling this problem. In most cases, the most efficient way is to just crea6te a new editorial project and cvhop up a Quicktime of the whole sequence. 

Importing VFX shots
----------------------------------------------------------------------------------

If you're doing visual effect shots for a live action movie, most likely each cut in the EDL will represent a single shot. The challenge in this case is singling out the shots that will have CG in them. 

If you're doing a commercial with a couple of VFX shots, just import the EDL in one go, then tag the shots that need VFX. If you're doing a feature, on the other hand, you'll need to define the VFX shots in the editing project.

The editing project should - at the very least - contain:

* A *single* track with *All* shots in the movie - live action or CG.
* A separate track containing all CG shots. 

The shots in the VFX track will have the same position on the timeline as the corresponding shots in the liveaction track. It may use the clean plates, ro just blank placeholders.

Once you've exported these two tracks to EDL files, you should first ensure that the shots overlap completely. If there's a shot from ``00:08:12:01`` to ``00:08:16:20`` in the vfx track, there should be a shot at  the same location in the liveaction track. You can run ``VerifyEdl`` to assert that the two layers are in sync.::




Staying in sync with the edit
--------------------------------------------------------------------------------
Maintaining sync between the editing, the database and all 3d and comp files can be quite a nightmare. There's bound to be changes to the edit during production, meaning shots will be added and removed, the lengths of shots will change, as well as in and out points, position in the movie and so on. All these changes have to propagate and shit.

* The new timecodes have to be submitted to the database
* The animIn/out (the shot's start and end frames in the animation program) may need to be changed.
* Match moving may need to be done over again, new background plates must be scanned, etc.

Every time something changes in the edit, one has to go through quite a lot of steps like these. qShot will eventually get a lot of event triggers for edit changes, but for now, the focus is on keeping data in sync between the editor and the production team. 

Trust me, this can lead to unebelievable amounts of overtime and stress and swearing and geneeral unhappiness. 

Identifying shots
................................................................................

There are several ways of doing this. 

* **Using Comments.**

  Add comments to every shot in FinalCut. These are included in the EDL, so that qShot automatically inserts the data for each shot in the right place.

  Here's an example of a FinalCut EDL with seq and shot numbers in the comment: ::

    001  A004C003 V     C        16:58:14:15 16:58:20:15 10:00:23:23 10:00:29:23
    * FROM CLIP NAME:  A004_C003_05032N.MOV
    * COMMENT: 00200010
    FINAL CUT PRO REEL: A004_C003_05032N REPLACED BY: A004C003
  
  The comment first four digits in the comment, ``00200010``, corresponds to the sequence number; the last four to the shot number. So with qShot's default naming scheme, this beccomes ``q001_s001``

* **Using name of footage.**

  An alternative to using comments is to just make sure all footage imported into the editing software has the correct seq and shot in its file name. However, this will lead to complete chaos the moment the editor decides to use the same shot more than once in the edit. qShot will have no way of telling which shot is which since they both have the same seq/shot name. And trust me, the editor *will* use the same footage in several places, even though everything will be animated as separate shots later on.

* **Using seq/shot placeholders.**

  Finally, another way we've used in the past, is to create a separate track containing blank shots that have the correct seq/shot name (as described above with conforming animatics). qShot can then read an EDL of this track. The problem with this approach is that the poor editing assistant will have to very carefully move all those placeholders into place every time the editor has changed something.


Updating shotlists
................................................................................

Whenever you get a new edl from the editor, first run |edlDiff|. This checks the EDL for errors, such as multiple shots having the same comment, and outputs a web page showing any errors and what shots have been changed. You can find an example of such a page `here <pages/diffEdits.htm>`_.

Then run |update| which reads the new edl and updates the database. It creates any missing seqs or shots, while those no longer in use are retired.

Finally, run |exportShotGun| if you need to export the data to ShotGun.

.. |EditList| replace:: :class:`~qShot.core.edl.parse.EditList`
.. |EditDecision| replace:: :class:`~qShot.core.edl.parse.EditDecision`
.. |TimeCode| replace:: :class:`~qShot.core.edl.timecode.TimeCode`