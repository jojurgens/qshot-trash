import qshot
from qshot import Path

def oo000 ( ) :
 ii = [ ]
 oOOo = qshot . projectconfig ( ) . get_all ( 'edl_locations' , True )
 for O0 in oOOo :
  for o0O in O0 :
   for iI11I1II1I1I in Path ( o0O ) . files ( '*.edl' ) :
    ii . append ( iI11I1II1I1I )
 return sorted ( set ( ii ) ) # dd678f0980987098yu7-0yp8-98e5cb2f3f0688d3a3