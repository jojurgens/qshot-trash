#!/usr/bin/python
# -*- coding: utf-8-*-
'''
EDL
================================================================================
qBrain provides a number of tools for converting data from EDLs into seq and
shots with timecode data that can be used with qBrain and ShotGun.

For more details, read `this page<../text/edl.htm>`_.

Functions and classes avaialable by executing ``import edl``:

 * EditList
 * EditDecision
 * TimeCode
 * t2f
 * f2t
'''
from __future__ import absolute_import
from qshot.constants import FPS_DEFAULT as FPS
from .timecode import TimeCode, t2f, f2t


# avid:
'''
http://marcdubrois.blogspot.no/

EDL - Example


TITLE:   REEL 6 – 2010-03-23

002  097      V     C        00:00:04:05 00:00:05:18 06:00:00:00 06:00:01:13

* SOURCE RATE IS 24.000000

* FROM CLIP NAME:  097-001-LAYOUT-V01.MOV





Decryption


EventNumber - In the example above is value is : 002

ReelName - In the example above is value is :  097

TrackType - In the example above is value is :  V. Is Value can be :
V=Video
A=Audio
A2=Audio2
AA=Both Channels
C=Cut
D=Dissolve
W=Wipe
K=Key edit


EditType - In the example above is value is :  C
C=Cut
D=Dissolve
W=Wipe
K=Key edit
With Dissolve a transition duration is also add like this : D024

SourceIn - 00:00:04:05


SourceOut - 00:00:05:18


TimelineIn - 06:00:00:00


TimelineOut - 06:00:01:13

Note - In the example above is value is : * FROM CLIP NAME:  097-001-LAYOUT-V01.MOV

Note can be use to comment your edit list with a useful info like ClipName or
FrameRate in this Case.



In an EDL, each clip in your sequence is represented by a line of text called
an event, which has a unique event number. A clip in an EDL is defined by a
source reel name and two pairs of timecode In and Out points. The first pair
of timecode numbers describes the source tape (or clip) In and Out points.
The second pair describes the timecode location where that clip should be
placed onto a master tape (or Timeline).

'''