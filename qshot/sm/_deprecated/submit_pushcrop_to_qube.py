import os, socket
import sys
if sys.path[0] != r'C:\qvisten_pipeline\python\qube_api':
    sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
import qb
import qshot
from qshot.api._base import resolve
from qshot import Path

"""
import callbacks
reload(callbacks)
callbacks.ON_SCRIPT_LOAD.update({
    'NUKE_EXECUTE_ON_STARTUP': 'solan2_pushcrop',
    'NUKE_INPUT': 'C:/qvisten/solan2/footage/q002.0/shots/q002.0_s003.0/plate/anim1_t1/v001/q002.0_s003.0_anim1_t1_X1.%04d.exr',
    'NUKE_STARTFRAME': 1,
    'NUKE_ENDFRAME': 96,
    'NUKE_OUTPUT_EXR':  'C:/qvisten/solan2/footage/q002.0/shots/q002.0_s003.0/output_comp/v000/q002.0_s003.0_comp_v000.%04d.exr',
    'NUKE_OUTPUT_JPEG': 'C:/qvisten/solan2/footage/q002.0/shots/q002.0_s003.0/output_comp/v000/q002.0_s003.0_comp_v000.%04d.jpeg',
    'NUKE_LUT': 'Night'
})
callbacks.onScriptLoad()
"""

"""
C:/python2x/python.exe "C:/qvisten_pipeline/qshot-dev/qshot/entities/version/scan_folders_command_4.py" solan2 comp q002.0_s003.0,q004.0_s052.0,q006.0_s011.0,q006.0_s012.0,q006.0_s028.0,q009.0_s002.0,q009.0_s019.0,q009.0_s023.0,q009.0_s024.0,q009.0_s025.0,q009.0_s027.0,q009.0_s029.0,q012.0_s005.0,q012.0_s007.0,q016.0_s004.0,q016.0_s006.0,q016.0_s007.0,q018.0_s002.0,q018.0_s003.0,q018.0_s005.0,q019.0_s005.0,q019.0_s006.0,q020.0_s001.0,q020.0_s003.0,q020.0_s006.0,q020.0_s007.0,q022.0_s007.0,q026.0_s015.0,q026.0_s022.0,q027.0_s002.0,q027.0_s003.0,q027.0_s004.0,q027.0_s005.0,q027.0_s006.0,q027.0_s007.0,q027.0_s015.0,q027.0_s017.0,q027.0_s023.0,q027.0_s027.0,q032.0_s003.0,q036.0_s029.0,q039.0_s001.1,q039.0_s003.0,q040.0_s005.0,q045.0_s008.0,q046.0_s001.0,q046.0_s004.0,q046.0_s006.0,q046.0_s007.0,q051.0_s004.0,q056.0_s003.0,q058.0_s001.0,q060.0_s001.0,q063.0_s003.1,q065.0_s003.0,q065.0_s006.0,q065.0_s010.0,q065.0_s011.0,q067.0_s002.0,q067.0_s003.0,q067.0_s005.0,q067.0_s011.0,q067.0_s013.0,q071.0_s004.0,q071.0_s008.0,q071.0_s010.0,q071.0_s012.0,q071.0_s015.0,q072.0_s001.0,q073.0_s002.0,q079.0_s002.0,q079.0_s003.0,q079.5_s003.0,q082.0_s004.0,q084.0_s005.0,q088.0_s006.0,q088.0_s008.0,q090.0_s002.0,q095.0_s002.0,q100.0_s004.0,q100.0_s010.0,q100.0_s011.0,q100.0_s012.0,q101.0_s001.0,q103.0_s003.0,q104.0_s002.0,q104.0_s005.0,q109.0_s006.0,q109.0_s008.0,q109.0_s013.0,q113.0_s010.0,q119.0_s005.0,q120.0_s006.0,q120.0_s008.0,q125.0_s019.0,q126.0_s017.0,q126.0_s027.0,q126.0_s043.0,q126.0_s057.0,q127.0_s002.0,q127.0_s004.0,q127.0_s007.0,q127.0_s010.0,q127.0_s012.0,q127.0_s015.0,q127.0_s016.0,q127.0_s018.0,q127.0_s021.0,q127.0_s022.0,q127.0_s030.0,q127.0_s032.0,q127.0_s034.0,q127.0_s036.0
C:/qvisten_pipeline/qshot-dev/qshot/programs/dragon/scan_scene_command.py denoise_shot solan2 q002.0_s003.0,q004.0_s052.0,q006.0_s011.0,q006.0_s012.0,q006.0_s028.0,q009.0_s002.0,q009.0_s019.0,q009.0_s023.0,q009.0_s024.0,q009.0_s025.0,q009.0_s027.0,q009.0_s029.0,q012.0_s005.0,q012.0_s007.0,q016.0_s004.0,q016.0_s006.0,q016.0_s007.0,q018.0_s002.0,q018.0_s003.0,q018.0_s005.0,q019.0_s005.0,q019.0_s006.0,q020.0_s001.0,q020.0_s003.0,q020.0_s006.0,q020.0_s007.0,q022.0_s007.0,q026.0_s015.0,q026.0_s022.0,q027.0_s002.0,q027.0_s003.0,q027.0_s004.0,q027.0_s005.0,q027.0_s006.0,q027.0_s007.0,q027.0_s015.0,q027.0_s017.0,q027.0_s023.0,q027.0_s027.0,q032.0_s003.0,q036.0_s029.0,q039.0_s001.1,q039.0_s003.0,q040.0_s005.0,q045.0_s008.0,q046.0_s001.0,q046.0_s004.0,q046.0_s006.0,q046.0_s007.0,q051.0_s004.0,q056.0_s003.0,q058.0_s001.0,q060.0_s001.0,q063.0_s003.1,q065.0_s003.0,q065.0_s006.0,q065.0_s010.0,q065.0_s011.0,q067.0_s002.0,q067.0_s003.0,q067.0_s005.0,q067.0_s011.0,q067.0_s013.0,q071.0_s004.0,q071.0_s008.0,q071.0_s010.0,q071.0_s012.0,q071.0_s015.0,q072.0_s001.0,q073.0_s002.0,q079.0_s002.0,q079.0_s003.0,q079.5_s003.0,q082.0_s004.0,q084.0_s005.0,q088.0_s006.0,q088.0_s008.0,q090.0_s002.0,q095.0_s002.0,q100.0_s004.0,q100.0_s010.0,q100.0_s011.0,q100.0_s012.0,q101.0_s001.0,q103.0_s003.0,q104.0_s002.0,q104.0_s005.0,q109.0_s006.0,q109.0_s008.0,q109.0_s013.0,q113.0_s010.0,q119.0_s005.0,q120.0_s006.0,q120.0_s008.0,q125.0_s019.0,q126.0_s017.0,q126.0_s027.0,q126.0_s043.0,q126.0_s057.0,q127.0_s002.0,q127.0_s004.0,q127.0_s007.0,q127.0_s010.0,q127.0_s012.0,q127.0_s015.0,q127.0_s016.0,q127.0_s018.0,q127.0_s021.0,q127.0_s022.0,q127.0_s030.0,q127.0_s032.0,q127.0_s034.0,q127.0_s036.0
C:/qvisten_pipeline/qshot-dev/qshot/programs/dragon/scan_scene_command.py cleanup_shot solan2 q002.0_s003.0,q004.0_s052.0,q006.0_s011.0,q006.0_s012.0,q006.0_s028.0,q009.0_s002.0,q009.0_s019.0,q009.0_s023.0,q009.0_s024.0,q009.0_s025.0,q009.0_s027.0,q009.0_s029.0,q012.0_s005.0,q012.0_s007.0,q016.0_s004.0,q016.0_s006.0,q016.0_s007.0,q018.0_s002.0,q018.0_s003.0,q018.0_s005.0,q019.0_s005.0,q019.0_s006.0,q020.0_s001.0,q020.0_s003.0,q020.0_s006.0,q020.0_s007.0,q022.0_s007.0,q026.0_s015.0,q026.0_s022.0,q027.0_s002.0,q027.0_s003.0,q027.0_s004.0,q027.0_s005.0,q027.0_s006.0,q027.0_s007.0,q027.0_s015.0,q027.0_s017.0,q027.0_s023.0,q027.0_s027.0,q032.0_s003.0,q036.0_s029.0,q039.0_s001.1,q039.0_s003.0,q040.0_s005.0,q045.0_s008.0,q046.0_s001.0,q046.0_s004.0,q046.0_s006.0,q046.0_s007.0,q051.0_s004.0,q056.0_s003.0,q058.0_s001.0,q060.0_s001.0,q063.0_s003.1,q065.0_s003.0,q065.0_s006.0,q065.0_s010.0,q065.0_s011.0,q067.0_s002.0,q067.0_s003.0,q067.0_s005.0,q067.0_s011.0,q067.0_s013.0,q071.0_s004.0,q071.0_s008.0,q071.0_s010.0,q071.0_s012.0,q071.0_s015.0,q072.0_s001.0,q073.0_s002.0,q079.0_s002.0,q079.0_s003.0,q079.5_s003.0,q082.0_s004.0,q084.0_s005.0,q088.0_s006.0,q088.0_s008.0,q090.0_s002.0,q095.0_s002.0,q100.0_s004.0,q100.0_s010.0,q100.0_s011.0,q100.0_s012.0,q101.0_s001.0,q103.0_s003.0,q104.0_s002.0,q104.0_s005.0,q109.0_s006.0,q109.0_s008.0,q109.0_s013.0,q113.0_s010.0,q119.0_s005.0,q120.0_s006.0,q120.0_s008.0,q125.0_s019.0,q126.0_s017.0,q126.0_s027.0,q126.0_s043.0,q126.0_s057.0,q127.0_s002.0,q127.0_s004.0,q127.0_s007.0,q127.0_s010.0,q127.0_s012.0,q127.0_s015.0,q127.0_s016.0,q127.0_s018.0,q127.0_s021.0,q127.0_s022.0,q127.0_s030.0,q127.0_s032.0,q127.0_s034.0,q127.0_s036.0
"""


def submit(shots, projectname=None):
    messages = []
    jobs = []
    shots = resolve('Shot', shots, projectname, joinedload=['takes','versions'])
    if not isinstance(shots, list):
        shots = [shots]
    for s in shots: # s = shots[0]
        # assert that no comp version exists
        if [v for v in s.versions if v.step=='comp' and not v.retired]:
            messages.append('%s already has a comp version.' % s.code)
            continue

        cleanup = False
        for v in s.versions:
            if v.step=='cleanup':
                cleanup = True
                continue
            if v.step=='cleanup':
                print '$s has more than one cleanup version' % v

        if cleanup:
            job = _submit_cleanup_version(s, v, messages)
        else:
            job = _submit_denoised_version(s, v, messages)
        if job:
            jobs.append(job['id'])

    print '\n'.join(sorted(messages))
    shots[0].commit()
    return messages, jobs

def _submit_denoised_version(s, v, messages):
    # assert that there's only ONE anim take, and only ONE exposure (deal w the rest later)
    animtakes = [t for t in s.takes if 'anim' in str(t.layer) \
                 and str(t.status) not in ('None', '', 'Planned')]
    if len(animtakes) == 0:
        messages.append('%s has no animation takes.' % s.code)
        return
    elif len(animtakes) > 1:
        animtakes = [x for x in animtakes if x['status'] not in ('omt','rej')]
        if len(animtakes) > 1:
            messages.append('%s has more than one animation takes.' % s.code)
            return

    take = animtakes[0]
    if take.exposures > 1:
        messages.append('%s has more than one exposure.' % take.code)
        return

    # find the denoised anim version
    denoise = [v for v in take.versions if v.step=='denoise']
    if len(denoise) != 1:
        messages.append('Take %s does not have a single denoise version.' % take.code)
        return
    denoise = denoise[0]

    job = submit_shot(s, denoise, take)
    return job


def _submit_cleanup_version(s, v, messages):
    return submit_shot(s, v, None, True)

def submit_shot(s, version, take, SUBMITTING_CLEANUP_HACK_COCKSUCKER=False):
    output = ('C:/qvisten/solan2/footage/{seqname}/shots/{shotname}/output_comp/'
              'v000/{shotname}_comp_v000.%04d.').format(seqname = s.seqname,
                                                        shotname = s.code)
    env = {
        'NUKE_EXECUTE_ON_STARTUP': 'solan2_pushcrop',
        'NUKE_INPUT':       version.pathXX(True),
        'NUKE_STARTFRAME':  str(version.source_in),
        'NUKE_ENDFRAME':    str(version.source_out),
        'NUKE_OUTPUT_EXR':  output+'dpx',
        'NUKE_OUTPUT_JPEG': output+'jpeg',
        'NUKE_LUT':         s.lut or '',
        'QUBE':             '1',

        'NUKE_PATH': os.getenv('NUKE_PATH'),
        'FOUNDRY_LICENSE': "\\\\QLICENSE\\license\\foundry_client.lic"}
    for k,v in env.items():
        if '\\' in v and not v.startswith('\\\\'): # replace slashes in none-unc paths
            env[k] = v.replace('\\','/')

    print '-'*80
    print s
    for k in ('NUKE_INPUT','NUKE_STARTFRAME','NUKE_ENDFRAME','NUKE_LUT','NUKE_OUTPUT_EXR'):
        print '      '+k.ljust(20,'.')+str(env[k])

    if SUBMITTING_CLEANUP_HACK_COCKSUCKER:
        framerange_str = '%i-%i' % (version['source_in'], version['source_out'])
        env['NUKE_FILENAME'] = ('C:/qvisten/solan2/footage/{seqname}/shots/{shotname}/comp/'
                                '{shotname}_comp_v000_qshot.nk').format(seqname = s.seqname,
                                                                        shotname = s.code)
        #"C:\QVISTEN\solan2\footage\q004.0\shots\q004.0_s008.0\comp\q004.0_s008.0_cleanup_v001_eva.nk"

    else:
        framerange_str = '1-%i' % take['length_real']
    nuke_exe = "S:/pipeline/programfiles/applications/Nuke9Current/Nuke9.0.exe"
    nukefile = 'C:/QVISTEN/solan2/footage/templates/solan2_comp_template_v002.nk'
    cmd = str((r'"%(nuke_exe)s" -t -x '
               '-- "%(nukefile)s"  '
               'QB_FRAME_START,QB_FRAME_END,QB_FRAME_STEP') % locals())

    qube_args = {
        'agenda':    qb.genchunks(10, framerange_str),
        'cpus':      6,#renderconfig.get_setting('nuke', 'cpus'), # todo: config license count
        'name':      str('solan2: crop %s (nuke)' % s.code),
        'prototype': 'cmdrange',
        'env':       env,



        'priority':  1,
        'groups':    'sm',
        'omitgroups':'hq',
        'omithosts':'sm01',


        'reservations':'global.nuke=1,host.processors=1+',
        'prod_show':   'solan2',
        'prod_custom1': 'nuke_crop',
        'hostorder':    '+host.comprank',
        #'kind':        'nuke_crop',
        'package' : {
            '--hello': 'p9thigklut7ip9u',
            '--hostname': socket.gethostname(),
            '--qshot_version': getattr(qshot, '__detailed_version__', qshot.__version__),

            'executable':     nuke_exe,
            'cmdline':        cmd,
            'simpleCmdType':  'Nuke (cmdline)',
            'script':         nukefile,
            'rangeChunkSize': 10,
            'rangeExecution': 'chunks:10',
            'range':          framerange_str,
            'regex_highlights': 'qSubmit*|qread*|qnuke*',

            # wtffff
            'frameCount': int(version.source_out)
        }
    }
    for k,v in env.items():
        qube_args['package']['-'+k] = v

    Path(output).parent.mkdir()

##    for k,v in qube_args.items():
##        if isinstance(v, unicode):
##            qube_args[k] = str(v)

    qube_args = string_dict(qube_args)
    try:
        job = qb.submit(qube_args)[0]
    except TypeError:
        job = {'id':-1}
        pass
    s.add_tag('nuke_crop')
##    metadata = s.data
##    metadata.setdefault('nuke_crop', [])
##    metadata['nuke_crop'].append(job['id'])
##    s.add_data(None, metadata)
    s.commit()
    return job

##        # assert that no comp version exists
##        range_str = '1-%i' % take['length_real']
##        args = {
##            'name': str('solan2:crop '+take['code']),
##            #'agenda':    qb.genchunks(1, range_str),
##            'agenda_timeout': 60,
##            'retrysubjob':    5,
##            'retrywork':      5,
##            'cpus':          36,
##            'groups': 'ANALBJELKE',
##            'prototype':     'cmdrange',
##            'priority':      20,
##            'prod_show':     'solan2',
##            'label':         UUID,
##            'hosts':         HOSTS,
##            #'hosts': 'rb25,Stasjon78',
##            'reservations':  'host.processors=1+',
##            'package' : {
##                'cmdline':        str(CONVERT_FRAME_SCRIPT + ' ' + frame_path),
##                'prototype':     'cmdrange',
##                'instances':       36,
##                'priority':        30,
##                'padding':         4,
##                'range':          range_str,
##                'regex_highlights': r'^\b(EXR)',
##                'regex_outputPaths': r'Converting to (.*)'
##                },
##            'env': env
##        }
##        job_exr = qb.submit(args)

        # s.add_tag('billy_bob_boom')


def string_dict(data):
    """Recursively replaces all ocurrences of unicode with string in a dict"""
    for k, v in data.items():
        if isinstance(v, long):
            #print 'long value', k,v
            v = int(v)
            data[k] = v
        if isinstance(k, unicode):
            print 'unicode key', k
            data[str(k)] = data.pop(k)
            k = str(k)
        if isinstance(v, unicode):
            print 'unicode value', k, v
            data[k] = str(v)
#         elif isinstance(v, list):
#             for i, vv in enumerate(v):
#                 if isinstance(vv, unicode):
#                     v[i] = str(vv)
#                 if isinstance(vv, dict):
#                     v[i] = string_dict(vv)
        elif isinstance(v, dict):
            data[k] = string_dict(v)
    return data

def menuitem(menu): # 2.37 pushCrop
	reply = QtGui.QMessageBox.question(menu,
	                                   'Are you sure you want to_',
	                                   'Are you sure you want to submit a crop/pushin job?\nThis is NOT the same as a denoise job!',
	                                   QtGui.QMessageBox.No | QtGui.QMessageBox.Yes,
	                                   QtGui.QMessageBox.Yes)
	if reply==QtGui.QMessageBox.No:
		return
	shots = [x.sourcedata for x in menu.selected]

	messages, jobs = submit(shots)
	messages, jobs
	text = ''
	if jobs:
		text += 'Submitted %i job%s\n' % (len(jobs), ('','s')[len(jobs)>1])
	else:
		text += 'No jobs submitted\n'
	if messages:
		text += '\n'.join(messages)
	QtGui.QMessageBox.information(menu, 'Submited Crop Jobs', text,
	                              QtGui.QMessageBox.Ok)

if __name__=='__main__':
    submit('q004.0_s013.0', 'solan2')