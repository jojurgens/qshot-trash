qshot
=====

The pipeline that ate Tokyo

3.0-beta36
-----------------------------------------------
May/June 2018
* Fixes fixes fixes
* Add/remove/update rows; inject thumbnails
* More save data fixes and improvements
* Mega simplify qgrid.data
  - Use original sourcedata dict for each row.
  - Mush simpler injecting of data
  - Add/remove/update rows, thumbnails.


3.0-beta 34-35
-----------------------------------------------

* Screengrab and paste/grab thumbnail; improved screengrab functionality; aspect ratio
* Simplified qgrid.DisplayData.rows
  Use RowData class for source data - not just dict or sdict.


3.0-beta32a
-----------------------------------------------

First beta release of Qshot 3.0 gui - 2018-04-09

* Saving data fixed in most places
* Preference saving very broken
* Sidebars mostly work
* Tabs can be moved around, but *not* torn off. Tab layout is not saved
* Saving grid colors is broken


3.0-beta31
-------------------------------------
*March 2018 - synced with ALL branches*

* Used by Carl for MsProjectSync; Arnfinn for Sabeltann TripleTex sync.
* Merged Nuke Qube submitter back into default submit_qube.py

3.0-beta30
-------------------------------------

3.0-beta30b - February 20: Fixed Tripletex standalone

*October 2017 - synced with Qshot 2.6.10*
* Released February 9, 2018 - used in Nuke and standalone
* Refactoring various config systems
* Gui improvements
* Fixed Version playback; improved loading of versions in shotlist
* Updated MsProject sync for Kutoppen
* A lot of App refactor; got rid of Engine
* Experimental Sql session based on Flask module

Released February 2018. Used in Nuke and standalone, not in Maya
Used on Solan and Kutoppen

3.0-beta29
-------------------------------------
*September 2017 - synced with Qshot 2.6.9*

* Used on Solan and outside Maya
* Combine App and PySide refactor branches.

3.0-PySide2
-------------------------------------
*September 2017*

* Works in Maya 2018
* QLoad - a lot of bugfixes and improvements

Qshot 2.6.9
-------------------------------------
*September 2017*
Subshots
Auto submit denoise


Qshot 2.6.8
-------------------------------------
*April/May 2017 - used at end of Elias and Knerten 4*
* Render Info - subtab that shows info about previous renders on each shot.
* Qube integration: Search shots by their Qube render status.
* Lots of render statistics tools

Qshot 2.6.7
-------------------------------------
*February 2017*
* Major updates to TaskStatus window
* Activity Panel
