##EDLS = [
##    ('solan2',  'Solan 2 - q078.0-q084.0',
##     r'C:\QVISTEN\solan2\editorial\publish\edl\2015_04_14_Solan2_q78-q84.edl'),
##
##    ('solan2',  'Solan 2 - 2015_04_20_Solan2_felleskjopet',
##     r'C:\QVISTEN\solan2\editorial\publish\edl\2015_04_20_Solan2_felleskjopet.edl'),
##
##    ('solan2',  'Solan 2 - 2015_04_20_Solan2_gilde',
##     r'C:\QVISTEN\solan2\editorial\publish\edl\2015_04_20_Solan2_gilde.edl'),
##
##    ('solan2',  'Solan 2 - 2015_04_20_Solan2_posten',
##     r'C:\QVISTEN\solan2\editorial\publish\edl\2015_04_20_Solan2_posten.edl'),
##
##    ('solan2',  'Solan 2 - 2015_04_20_Solan2_tine',
##     r'C:\QVISTEN\solan2\editorial\publish\edl\2015_04_20_Solan2_tine.edl'),
##
##    ('knutsen', 'Knutsen_Trailer_International_2015-04-16',
##     r"N:\knutsen\promotion_presentation\trailer\editorial\publish\Knutsen_Trailer_International_2015-04-16.edl"),
##
##    ('knutsen', 'Knutsen_Trailer_Norwegian_2015-04-16',
##     r"N:\knutsen\promotion_presentation\trailer\editorial\publish\Knutsen_Trailer_Norwegian_2015-04-16.edl"),
##
##    ('knutsen', 'Knutsen Final(ish) Edit',
##     r"N:\knutsen\editorial\projects\Knutsen_2015-04-29.edl")
##]

EDL_PATHS = [
    ('hakkebakke', r"G:\hakkebakke\editorial\publish\reel"),
    ('elias', r"N:\elias\editorial\publish\reel"),
    ('solan2', r'C:\QVISTEN\solan2\editorial\publish\edl2'),
    ('knutsen',r'N:\knutsen\promotion_presentation\trailer\editorial\publish'),
    ('knutsen',r'N:\knutsen\editorial\publish\edl_reels')]
from qshot import Path
EDLS = []
for projectname, edldir in EDL_PATHS:
    if Path(edldir).exists():
        for edl in Path(edldir).files('*.edl'):
            EDLS.append((projectname, edl.stem, edl))
