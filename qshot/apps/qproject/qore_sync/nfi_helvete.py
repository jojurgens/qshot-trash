if __name__=='__main__':
    # Add this version of Qshot to top of sys.path when running this file directly
    import os, sys, imp; x = os.path.dirname(__file__)
    while os.path.basename(x) != 'qshot':
        x = os.path.dirname(x)
    imp.load_module('startup', *imp.find_module('startup', [x])).startup()
    del(x,imp)

import datetime as dt
from qshot.qsix import unicode
from qshot.sql.model import TaskGroupDefault, TaskGroup, TaskWork, Task, Project
from qshot.sql.helpers import print_query, format_query
import qshot.apps.qclock.api.filemaker as fm
import qshot.api.db as db
from qshot.sql import events
events.NO_EVENTS2 = True


def sync_studioactivities_taskgroupdefaults():
    studio_activities = fm.execute_fm_query('SELECT * FROM qa_activitiesstudio',
                                     admin_user=True) # type: ignore # type: list[dict]
    acdict = {}
    for ac in studio_activities:
        nfi = ac['number']
        if nfi in acdict:
            nfi
        acdict[nfi] = ac

##        acdict.setdefault(nfi, [])
##        if len(acdict[nfi]):
##            nfi
##        acdict.append()
##        acdict[nfi][ac['label']] = ac
##        acdict[nfi][ac['name']] = ac

    tgdefs = db.execute_query('SELECT * FROM taskgroupdefault')# type: list[dict]
    tgdefs = {}
##    for acstudio in
    {tg['number']: tg for tg in tgdefs}

    moreboogers = []
    for i, (number, ac) in enumerate(acdict.items()):
        if number not in tgdefs:
            data = dict(
                code           = ac['name'],
                label          = ac['label'],# if unicode(ac['label']).lower()!=unicode(ac['name']).lower() else '',
                category       = '%s %s' % (ac['category'], ac['category_label'].upper()),
                category_label = ac['category_label'],
                number         = number,
                created_at     = ac['created'],
                version        = 1,
                id             = ac['id'],
                fm             = ac['id'],
                created_by_str = 'Qore',
                description    = ac['description'],
                qshot_type     = ac['qs_entity_type'],
                asset_type     = ac['qs_asset_type'],
                step           = ac['qs_step']
            )
            print(data)
            tgdef = TaskGroupDefault(**data)
            tgdef.add_to_session()
            moreboogers.append(tgdef)
            TaskGroupDefault.commit()



##def helvete():
##    pissfuckers = TaskGroupDefault.find(TaskGroupDefault.version>0)
##    pissdict = {}
##    for piss in pissfuckers:
##        pissdict.setdefault(piss.number, [])
##        pissdict[piss.number].append(piss)
##    for piss in list(pissdict.keys()):
##        if len(pissdict[piss])==1:
##            pissdict.pop(piss)
##    pissdict
##    for num, fuck in pissdict.items():
##        names = [x['code'] for x in fuck]
##        names = sorted(set(names))
##        if len(names)>1:
##            print(num)
##            errors = ['    v{version}: {code}'.format(**entry.DATA)
####                      '        UPDATE TaskGroupDefault set version=-2 WHERE id={id}'.format(**entry.DATA)
##                      for entry in fuck]
##            print('\n'.join(sorted(errors)))
##    pissdict

if __name__=='__main__':
    sync_studioactivities_taskgroupdefaults()
##	try:
##		sync_activities_taskgroup()
##		if len(sys.argv)>1:
##			print('Done. This window will close pretty soon (press Control-C to close it now)')
##			import time
##			time.sleep(int(sys.argv[-1]))
##	except Exception as err:
##		import traceback
##		ex_type, ex, tb = sys.exc_info()
##		print(traceback.format_exc(tb))
##		if not os.getenv('WINGDB_ACTIVE'):
##			raw_input('')
##		# Raise the actual exception. This is so we can do further debug when
##		# running in Wing/PyCharm
##		six.reraise(*sys.exc_info())


"""
381811
#    1: - OVERTID SJEFSFOTOGRAF 1580
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1580
#    2: - OVERTID  SJEFSFOTOGRAF 536
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=536
111811
#    1: - OVERTID SJEFSFOTOGRAF 1744
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1744
#    2: - OVERTID  SJEFSFOTOGRAF 148
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=148
211811
#    1: - OVERTID SJEFSFOTOGRAF 1566
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1566
#    2: - OVERTID  SJEFSFOTOGRAF 210
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=210
104091
#    1: OVERTID ANNET PERSONALE 2023
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2023
#    2: - OVERTID ANNET PERSONALE 112
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=112
553421
#    1: - OVERTID VFX PERSONALE 1344
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1344
#    2: - OVERTID DFX PERSONALE 814
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=814
331313
#    1: HOD OF SET DEPARTMENT 1955
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1955
#    2: - OVERTID SCENOGRAF 346
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=346
718756
#    1: ANDRE DEKORASJONER 1432
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1432
#    2: DEKORASJONER 966
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=966
718774
#    1: ANNEN ANNONSERING 2176
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2176
#    2: BOARDSKAMPANJE 973
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=973
718773
#    1: ANNONSER UKEPRESSE 2068
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2068
#    2: ANNEN PRINTANNONSERING 972
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=972
718772
#    1: ANNONSER FAGTIDSSKRIFTER 1794
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1794
#    2: STØTTEANNONSERING KINO 971
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=971
718775
#    1: BOARDSKAMPANJE 1975
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1975
#    2: ANNONSERING PRINT MEDIER/ BOARDS 1006
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1006
#    2: TV REKLAME 974
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=974
718732
#    1: SENSURAVGIFT 1827
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1827
#    2: AVGIFT MEDIETILSYNET 957
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=957
809073
#    1: DAGPENGER/DIETTER 1551
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1551
#    2: DIETTER * 1043
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1043
718741
#    1: DESIGN ANNONSER 1860
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1860
#    2: DESIGN ANNONSER 1001
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1001
#    2: DESIGN MATERIELL 961
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=961
718742
#    1: DESIGN DEKORASJON 1564
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1564
#    2: DESIGN DEKORASJONER 962
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=962
808740
#    1: DESIGN PLAKAT/PROGRAM 2090
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2090
#    2: DESIGN PLAKATER/PROGRAM 1028
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1028
718740
#    1: DESIGN PLAKATER 2150
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2150
#    2: DESIGN PLAKATER 960
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=960
#    2: DESIGN PLAKATER/FLYER 1000
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1000
553420
#    1: VFX PERSONALE 1493
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1493
#    2: DFX PERSONALE 813
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=813
553410
#    1: VFX SUPERVISOR PRODUKSJON 1338
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1338
#    2: DFX SUPERVISOR 811
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=811
719073
#    1: DIETTER / MAT VED REISE 1187
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1187
#    2: DIETTER * 1015
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1015
#    2: DIETTER / MAT VED REISE 987
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=987
718578
#    1: DIGITALE VISNINGSKOPIER (DCP) 2064
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2064
#    2: DIGITAL FILMLEVERING 942
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=942
#    2: PRODUKSJON VISNINGSKOPI/ DEMO 996
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=996


718715
#    1: SCANNING AV BILDER 2132
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2132
#    2: EKSTRA STILLSOPPTAK 947
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=947
718760
#    1: ELECTRONIC PRESS KIT 2164
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2164
#    2: ELECTRONIC PRESS KIT 967
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=967
#    2: ELEKTRONISK PRESSEMATERIELL 1004
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1004
331312
#    1: HEAD OF SET DEPARTMENT 1954
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1954
#    2: SCENOGRAF 345
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=345
804017
#    1: INNLEID LANSERINGSKONSULENT 1734
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1734
#    2: HONORAR INNLEID LANSERINGSKONSULENT 1020
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1020
713710
#    1: LANSERINGSANSVARLIG 1631
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1631
#    2: HONORAR LANSERINGSANSVARLIG 995
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=995
#    2: LANSERINGSANSVARLIG 938
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=938
804016
#    1: OVERSETTER 1733
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1733
#    2: HONORAR OVERSETTER 1019
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1019
809072
#    1: HOTELLOPPHOLD 1116
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1116
#    2: HOTELLOPPHOLD * 1042
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1042
719072
#    1: HOTELLOPPHOLD 1186
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1186
#    2: HOTELLOPPHOLD * 1014
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1014
#    2: HOTELLOPPHOLD 986
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=986
808779
#    1: INTERNETTPROFILERING 2107
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2107
#    2: INTERNETT-PROFILERING 1036
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1036
718778
#    1: INTERNETT-PROFILERING 1129
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1129
#    2: INTERNETT-PROFILERING 1007
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1007
#    2: SOSIALE MEDIER 977
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=977
718777
#    1: RADIO REKLAME 2179
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2179
#    2: INTERNETTANNONSERING 976
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=976
719090
#    1: LEID TRANSPORT 1200
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1200
#    2: LEID TRANSPORT, TAXI 1017
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1017
808266
#    1: LYDARBEID VED VERSJONERING 1828
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1828
#    2: LYDARBEID ved VERSJONERING 1021
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1021
718708
#    1: MARKEDSANALYSE/TESTING 2128
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2128
#    2: MARKEDSANALYSE/ TESTING 998
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=998
#    2: MARKEDSANALYSE/TESTING 945
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=945
718779
#    1: SOSIALE MEDIER PROFILERING 2181
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2181
#    2: MODERATOR/ DRIFTING SOSIALE MEDIER 1008
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1008
#    2: MODERATOR/DRIFTING SOSIALE MEDIER 978
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=978
808780
#    1: PRESENTASJON/PRESSEKONFERANSE 1623
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1623
#    2: REPRESENTASJON/PRESSEKONF. 1037
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1037
718725
#    1: PRODUKSJON MUSIKKVIDEO 1809
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1809
#    2: PRODUKSJON CONTENT/BAKGR. MATERIALE 954
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=954
718723
#    1: PRODUKSJON FEATURETTES 2165
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2165
#    2: PRODUKSJON RADIO SPOTS 952
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=952
718722
#    1: PRODUKSJON RADIO SPOTS 1206
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1206
#    2: PRODUKSJON TV SPOTS 951
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=951
718720
#    1: PRODUKSJON TRAILER/TEASER 2134
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2134
#    2: PRODUKSJON TEASER 949
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=949
#    2: PRODUKSJON TRAILER/ TEASER 999
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=999
718721
#    1: PRODUKSJON TV SPOTS 2135
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2135
#    2: PRODUKSJON TRAILER 950
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=950
718776
#    1: TV REKLAME 2178
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2178
#    2: RADIO REKLAME 975
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=975
719070
#    1: REISEUTGIFTER 1185
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1185
#    2: REISEUTGIFTER * 1013
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1013
#    2: REISEUTGIFTER 985
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=985
809070
#    1: REISKOSTNADER 1821
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1821
#    2: REISEUTGIFTER * 1041
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1041
718621
#    1: REVISJON 1811
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1811
#    2: REVISJON (ved tilskudd over 200 000) 997
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=997
#    2: REVISJON 944
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=944
808621
#    1: REVISJON (ved tilskudd over 100') 2031
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2031
#    2: REVISJON   (Ved tilskudd over  200 000) 1025
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1025
718718
#    1: STILLSETT 2133
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2133
#    2: STILLSSETT 948
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=948
336351
#    1: STUDIOLEIE OPPTAK 1362
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1362
#    2: STUDIOLEIE OPPTAK  390
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=390
718729
#    1: SYNSTOLKING 2141
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2141
#    2: SYNSTOLKNING 956
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=956
808588
#    1: TEKSTING AV VISNINGSKOPI 2106
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2106
#    2: TEKSTING VISNINGSKOPI  1024
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1024
718745
#    1: TRYKKING PLAKATER 2154
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=2154
#    2: TRYKKING PLAKAT/FLYER 1002
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=1002
#    2: TRYKKING PLAKATER 964
        UPDATE TaskGroupDefault SET VERSION=-2 WHERE id=964

"""