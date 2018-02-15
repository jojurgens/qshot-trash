#!/usr/bin/python
# -*- coding: utf-8-*-

import sys
import qshot
from qshot import Path

if qshot.ROOT_EXTERNAL not in sys.path:
    sys.path.append(qshot.ROOT_EXTERNAL)
import untangle


def read(xmlfile):
    from qshot import Path
    xmlfile = Path(xmlfile)
    if not xmlfile.exists():
        return
    text = xmlfile.read()
    text = text.encode('utf-8')
    tree = untangle.parse(text)

    NOTES = {}

    data = _extract_node(tree.children[0], {}, NOTES, xmlfile)
    data['scene'] = {}
    for k, v in data.items():
        if isinstance(v, basestring):
            data['scene'][k] = data.pop(k)

    _extract_notes(NOTES, data)

    data = _cleanup(data)
    # fuck this cleanup shit
    for k, v in [(kk,vv) for kk,vv in data.items() if kk.startswith('X')]:
        for i, cam in enumerate(data[k]['cameraSettings']):
            data[k]['cameraSettings'][i] = _cleanup(cam)

    data['camera'] = _extract_camera(data)

    data['xml'] = {
        'path': xmlfile.str,
        'created': xmlfile.created().str,
        'modified': xmlfile.modified().str,
        'text': text
    }

    return data



def _extract_node(node, data, NOTES, xmlfile=''):
    used_names = {}
    data = node._attributes
    notes = []

    if node._name == 'scen_audio':
        data = {
            'soundFile': node._attributes['soundFile'],
            'soundFileRelative': node._attributes['soundFileRelative']}
        data.update(node.children[0]._attributes)
        return {'audio': data}

    if not node.children:
        name = node._name.replace('scen_','')
        if name == 'videoSource':
            pass
        elif node._attributes:
            return {node._name.replace('scen_',''): node._attributes}
        elif node.cdata:
            return {node._name.replace('scen_',''): node.cdata}


    for child in node.children:
        name = child._name
##        if node.children:
##            print node._name, node.children
##            pikkefitte = [_extract_node(c, -1, -1, xmlfile) for c in node.children]
##            print node._name, pikkefitte

        if name in ('scen_channels', 'scen_stereoSetup', 'scen_xsheetColumn',
                    'scen_dmx3Setup', 'scen_mocoSetup'):
            continue

        if name=='scen_edl':
            data['edl'] = []
            for c in child.children:
                data['edl'].append([int(c['file']), int(c['vframe'])])
            continue

        if name == 'scen_cameraSettings' \
           and child._attributes['camera']==u"UScreenCapture":
            continue
##           name = 'cameraSettings (%s)' % child._attributes['camera']
        elif name == 'scen_pass':
            name = child._attributes['name'] ##'scen_pass (%s)' % child._attributes['name']
        elif name=='scen_edl':
            name = 'edl'
        elif name == 'scen_xnote':
##            for x in child.children:
##                notes.append(x)
            notes = child
        elif name in data:
            used_names.setdefault(name, 0)
            used_names[name] += 1
            name = '%s (%i)' % (name, used_names[name])

        if name == 'scen_cameraSettings':
            name
        extracted = _extract_node(child, {}, NOTES, xmlfile)

        if not extracted:
            continue

        if extracted.keys()==['audio']: # fok dat
            data['audio'] = extracted['audio']

        elif notes:
            entry = notes._attributes
            if 'name' not in entry:
                # something strange in G:/solan3/footage/q009.0/xsheets/xsheet_q009.0.dgn/xsheet_q009.0_Take_s010-0/take.xml
                # copied to "C:\qvisten_pipeline\qshot-dev\qshot\programs\dragon\takefuckfail.xml"
                import qshot.core
                msg = 'xml read fail: %s' % xmlfile
                print msg
                # Got 33 000 of these on messages on Rollbar, so let's turn it off
                # and wait for the SM people to complain about Qshot not updating
                ##qshot.core.ErrorLogger().report_rollbar_message(msg)
            else:
                name = entry['name'].lower()
                NOTES.setdefault(name, [])
                for c1 in notes.children:
    ##              values = c1._attributes
    ##              values['frame'] = int(values['frame'])
                    NOTES[name].append(c1._attributes)
    ##                for c2 in c1.children:
    ##                    print '       c2',c2._name, c2._attributes

        elif sorted(extracted.keys()) == [u'property', u'value']:
            if extracted['property'] in ('External Flash', 'color', 'Picture Style',):
                continue
            data[extracted['property']] = extracted['value']
##            print  extracted['property'], extracted['value']

        elif extracted.keys()==['setting']:
            name = extracted['setting']['property']
            data[name] = extracted['setting']['value']

        else:
            name = name.replace('scen_','')
            if name == 'cameraSettings':
                # there may be some fringe cases where multiple cameras are used
                data.setdefault(name, [])
                data[name].append(extracted)
            elif name == 'xnote':
                # there may be some fringe cases where multiple cameras are used
                #if 'frame' in
                data.setdefault('notes', {})
                data['notes'].setdefault(extracted['name'], [])
                if 'note' in extracted:
                    data['notes'][extracted['name']].append(extracted['note'])
            elif name in data:
                data[name].update(extracted)
            else:
                data[name] = extracted

    return data


def _cleanup(item):
    for k, v in item.items():
        try:
            k = str(k)
        except UnicodeEncodeError:
            k = 'UNICODE ERROR'
        if v=='true':
            item[k] = True
        elif v=='false':
            item[k] = False
        elif isinstance(v, dict):
            item[k] = _cleanup(v)
        elif isinstance(v, list):
            item[k] = v
        elif v and isinstance(v, basestring):
            if all([x.isdigit() for x in v])\
               or v[0]=='-' and all([x.isdigit() for x in v[1:]]):
                try:
                    item[k] = int(v)
                except Exception as err:
                    'xml decode error (xsheet data?)', repr(err)
            else:
                try:
                    item[k] = unicode(v)
                except UnicodeEncodeError:
                    pass
        else:
            item[k] = str(v)
##                elif all([x.isdigit() for x in v.replace('.','')]):
##                    item[k] = round(float(v), len(v.split('.')[1]))
    return item



def _extract_camera(data):
    import qshot.programs.dragon.config as dconfig
    captureSource = data.pop('captureSource', dconfig.CAMERA)
    if isinstance(captureSource, dict):
        # quick hack
        captureSource = captureSource['captureSource']
    # Copy relevant camera info. If there is more than one exposure, use the
    # first one if 2; second one if 3 or more
    exposure = data['X1']
    # FixMe: Need to decide better which take to grab f-stop from
    if 'X3' in data:
        if 'X2' in data:  
            exposure = data['X2']  
        else: 
            # This bug has been there all the time, but only showed up after 
            # this function has been run for 3 years on 5600 takes on Solan 2, 
            # Hakkebakke and Solan 3 (q016-0_s027-0_Take_anim1-t1). 
            # At least it's fixed now...
            exposure = data['X1']

##    for exposure in [v for k,v in data.items() if k.startswith('X')]:
##        for cam in exposure['cameraSettings']:

    try:
        # This failed on solan3 when extracting xsheets
        # captureSource = 'Live! Cam Chat HD VF0790'
        camera = [x for x in exposure['cameraSettings'] \
                  if x['camera']==captureSource][0]
        camera['notes'] = data.pop('cameraNotes',{}).pop('cameraNotes','')
    except:
        camera = []

    return camera


def _extract_notes(NOTES, data):
    if not NOTES:
        data['notes'] = {}
        data['notes_frames'] = {}
        return

    notes2 = {}
    #data['notes'] = NOTES

    for category in NOTES:
        notes2.setdefault(category, {})
        for entry in NOTES[category]:
            notes2[category][int(entry['frame'])] = entry['message']

    fr = {}
    for category in NOTES:
        for entry in NOTES[category]:
            fr.setdefault(entry['frame'], {})
            fr[entry['frame']][category] = entry['message']
    data['notes'] = notes2
    data['notes_frames'] = fr




if __name__=='__main__':
    import time
    tm = time.time()
    data = read(r"N:\solan2\footage\q349.7\takes\q349-7_s001-0.dgn\q349-7_s001-0_Take_anim1-t3\take.xml")
    tm = round(time.time()-tm, 3)
    import pprint
    print pprint.pformat(data)
    print tm