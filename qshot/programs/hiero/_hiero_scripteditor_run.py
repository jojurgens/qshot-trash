import os, sys
import __main__

if not hasattr(__main__, 'QSCRIPTS_LOADED'):
    if not os.getenv('USERDOMAIN', os.getenv('DOMAIN', ''))=='QVISTEN':
        sys.path.append(r'C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts')
    else:
        sys.path.append(r'S:\pipeline\qscripts\qscripts_jj2\qscripts')
    import install.set_paths
    install.set_paths.main()

    if 'hiero' in sys.executable.lower():
        if not os.getenv('USERDOMAIN', os.getenv('DOMAIN', ''))=='QVISTEN':
            sys.path.insert(0, r'C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\external\MySQLdb_64_py26')
        else:
            sys.path.insert(0, r'S:\pipeline\external\python\site-packages-64')

    import qshot.programs.hiero.build_reel as reel
    import qshot.tools.conform as conform

    setattr(__main__, 'QSCRIPTS_LOADED', True)

reel.build(r"N:\solan\editorial\reels\edl\solan_r03.edl", fullres=False)


'''
import qshot.programs.hiero.wing as wing
reload(wing)

reload(conform)
reload(reel)

edlfiles = conform.get_edlfiles()
print '\n'.join(edlfiles)
'''
reload(conform)
reload(reel)

FULLRES = False

#reel1 = reel.build(r"N:\solan\editorial\reels\edl\solan_r01.edl", fullres=FULLRES)
#reel2 = reel.build(r"N:\solan\editorial\reels\edl\solan_r02.edl", fullres=FULLRES)
reel3 = reel.build(r"N:\solan\editorial\reels\edl\solan_r03.edl", fullres=FULLRES)
#reel4 = reel.build(r"N:\solan\editorial\reels\edl\solan_r04.edl", fullres=FULLRES)
#reel5 = reel.build(r"N:\solan\editorial\reels\edl\solan_r05.edl", fullres=FULLRES)
