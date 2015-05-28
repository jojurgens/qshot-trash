#!/usr/bin/python
# -*- coding: utf-8-*-

text = u"""  <scen:xnote alertable="false" name="SOUND">
    <scen:note alert="false" frame="127" message="E"/>
    <scen:note alert="false" frame="128" message="S"/>
    <scen:note alert="false" frame="130" message="T"/>
    <scen:note alert="false" frame="131" message="Tå"/>
    <scen:note alert="false" frame="132" message="å"/>
    <scen:note alert="false" frame="134" message="åP"/>
    <scen:note alert="false" frame="135" message="P"/>
    <scen:note alert="false" frame="136" message="PUH"/>
    <scen:note alert="false" frame="137" message="H"/>
    <scen:note alert="false" frame="138" message="-"/>
    <scen:note alert="false" frame="145" message="-END-"/>
    <scen:note alert="false" frame="11" message="-START-"/>
  </scen:xnote>
  <scen:xnote alertable="false" name="NORWEGIAN">
    <scen:note alert="false" frame="127" message="Stopp!"/>
  </scen:xnote>
  <scen:xnote alertable="false" name="ENGLISH">
    <scen:note alert="false" frame="127" message="Stop!"/>
  </scen:xnote>""".split('\n')

for i, line in enumerate(text):
    if 'frame="' in line:
        num = int(line.split('frame="')[1].split('"')[0])
        #frame = line.split( 
        text[i] = line.replace('"%s"'%num, '"%s"' % (num-10))
print '\n' * 10
print u'\n'.join(text)
