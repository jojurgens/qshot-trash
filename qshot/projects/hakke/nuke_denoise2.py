from qshot import Path
def do_denoise(sourcedir, destdir=''):
    """
    destdir = ''
    sourcedir = r"N:\hakkebakke_pilot\footage\q001.0\q001.0_s009.0\output_anim\v001"
    """
    sourcedir = Path(sourcedir)
    files = sourcedir.files('*.exr')

    read = [n for n in nuke.allNodes() if n.name()=='Read'][0]
    write1 = [n for n in nuke.allNodes() if n.name()=='Write_day_exr'][0]
    write2 = [n for n in nuke.allNodes() if n.name()=='Write_day_jpeg'][0]

    read['file'].setValue(files[0].splitnum('####', join=True))
    read['last'].setValue(len(files))
    nuke.root()['last_frame'].setValue(len(files))

    shotname = sourcedir.split('/')[4]
    destdir = destdir or sourcedir.parent
    outpath = Path(destdir, 'v002', shotname+'_t01_v002.####.')
    outpath.parent.mkdir()

    write1['file'].setValue(outpath+'exr')
    write2['file'].setValue(outpath+'jpeg')

    compdir = sourcedir.parent.parent / 'comp'
    compfile = (compdir+ '/%s_denoise.nk'%shotname)

    nuke.scriptSaveAs('N:/hakkebakke_pilot/footage/template/shots/%s_denoise.nk'%shotname)
#do_denoise(r"N:\hakkebakke_pilot\footage\q001.0\q001.0_s008.0\output_anim\v001")
#do_denoise(r"N:\hakkebakke_pilot\footage\q001.0\q001.0_s009.0\output_anim\v001")
#do_denoise(r"N:\hakkebakke_pilot\footage\q001.0\q001.0_s014.0\output_anim\v001")
#do_denoise(r"N:\hakkebakke_pilot\footage\q001.0\q001.0_s018.0\output_anim\v001")
#do_denoise(r"N:\hakkebakke_pilot\footage\q001.0\q001.0_s019.0\output_anim\v001")

do_denoise(r"N:\hakkebakke_pilot\footage\q001.0\q001.0_s017.0\output_anim\v001_t01",
           r"N:\hakkebakke_pilot\footage\q001.0\q001.0_s017.0\output_anim\v002_t01")

do_denoise(r"N:\hakkebakke_pilot\footage\q001.0\q001.0_s017.0\output_anim\v001_t02",
           r"N:\hakkebakke_pilot\footage\q001.0\q001.0_s017.0\output_anim\v002_t02")