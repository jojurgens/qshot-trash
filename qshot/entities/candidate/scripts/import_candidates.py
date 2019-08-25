# -*- coding: utf-8-*-

"""
conda install -y jupyter
conda install -y sqlalchemy
conda install fire -y -c conda-forge
conda install -y -c conda-forge google-api-python-client
"""

# df['broader_category'] = df['category_slug'].str.split('/').str.get(0)
# df['created_at'] = pd.to_datetime(df['created_at'])
# %YX7(&KRHifjfiBOXxrH@ZYb
# https://www.qvistenanimation.no/wp-content/uploads/gravity_forms/


import os, sys, time
sys.path.append('C:\qvisten_pipeline\qshot')

try:
    import pandas as pd
    import numpy as np
except ImportError:
    raw_input('You need to install Pandas and Numpy for Python.\nPress Enter to attempt this, or close this window.\n')
    os.system(r"C:\Python27\_deploy_jupyter.bat")
    import pandas as pd
    import numpy as np

if os.getenv('USER', os.getenv('USERNAME'))=='jo':
    CSV = r"S:\Schedule\jo\job-application-2018-08-31.csv"
else:
    CSV = raw_input('\nEnter path to csv - or drag and drop it here - then press Enter\n')
CSV = CSV.replace('"','')

sys.path.insert(0, r'C:\qvisten_pipeline\qshot_testing\qshot-2.7')
_merge_func = lambda x: '/'.join([x[0].lower(), str(x[1]).split(' ')[0]])
import qshot

def get_csv_data(filepath=CSV, remove_duplicates=True):
    df = pd.read_csv(filepath, encoding = 'utf8')
    ## df[df['Name (Last)']=='Mukhanovsky']
    # Merge contents of two columns to new one, to try to weed out duplicates
    df['merge_column'] = df[['Email','Entry Date']].apply(_merge_func, axis=1)

    # Replace numpy.NaN entries with empty string
    df = df.astype(object).replace(np.nan, '')

    if remove_duplicates:
        # Find rows with duplicate email - eg 'walt@disney.com/2017-11-27'
        dupes = pd.concat(g for _, g in df.groupby("merge_column") if len(g) > 1)
        dupe_mail_date = [x[0] for x in dupes.groupby('merge_column')['merge_column'].unique()]

        # Replace "Stilling" on the dupe entries
        df.loc[df.merge_column.isin(dupe_mail_date), 'Stilling'] = 'Anything'

        # Remove duplicates - keep first
        df2 = df.drop_duplicates(subset='merge_column', keep='first', inplace=False)

        def _check_dupes(df, df2):
            # just assert we did it correctly
            seen = []
            dupelist = {'1':[],'2':[]}
            data1 = df.to_dict(orient='records')
            for x in data1:
                if x['merge_column'] in seen:
                    #print 'df1', x['merge_column']
                    dupelist['1'].append(x['merge_column'])
                seen.append(x['merge_column'])

            seen = []
            data2 = df2.to_dict(orient='records')
            for x in data2:
                if x['merge_column'] in seen:
                    #print 'df2', x['merge_column']
                    dupelist['2'].append(x['merge_column'])
                seen.append(x['merge_column'])
            assert len(dupelist['2'])==0
        _check_dupes(df, df2)
        return df2
    else:
        return df


def cleanup_csv(df):
    def _merge(x):
        return u' '.join([y for y in x if y])
    df['name'] = df[['Name (First)', 'Name (Middle)', 'Name (Last)']].apply(_merge, axis=1)

    _merge = lambda x: ' - '.join([y for y in x if y])
    df['how_find'] = df[['Where did you hear of us?', 'Where?']].apply(_merge, axis=1)

    def _map_to_bool(x):
        return x!=''
    for k in ('Norwegian Work Permit', 'Eu Work Permit', 'Design', 'Modelling',
              'Texturing', 'Render', 'Compositing (Nuke)'):
        df[k] = df[k].apply(_map_to_bool)

    def set_tags(x):
        tags = []
        if x.Design: tags.append('Design')
        if x.Modelling: tags.append('Modelling')
        if x.Texturing: tags.append('Texturing')
        if x.Render: tags.append('Render')
        if x['Compositing (Nuke)']: tags.append('Comp')
        return qshot.constants.TAG_SEPARATOR.join(tags)

    df['Tags'] = (df[['Design', 'Modelling', 'Texturing', 'Render', 'Compositing (Nuke)']]\
                  .apply(set_tags, axis=1))
    #df[['tags', 'Design', 'Modelling', 'Texturing', 'Render', 'Compositing (Nuke)']].to_dict('records')
    return df


def map_columns(df):
    # Rename columns
    MAPPING = [('merge_column',                 'code'              ),
               ('name',                         'name'              ),
               ('Entry Date',                   'submitted'         ),
               ('Stilling',                     'position'          ),
               ('Email',                        'email'             ),
               ('Phone number (or similar)',    'phone'             ),
               ('Nationality',                  'nationality'       ),
               ('Current City',                 'city'              ),
               ('Upload CV',                    'url_cv'            ),
               ('Showreel / Portfolio',         'url_showreel'      ),
               ('Showreel-password',            'showreel_password' ),
               ('From when are you available for hire?', 'from_when'),
               ('Years of relevant experience', 'years_experience'  ),
               ('Norwegian Work Permit',        'work_permit_nor'   ),
               ('Eu Work Permit',               'work_permit_eu'    ),
               ('Native Language',              'language'          ),
               ('Your IMDB-profile?',           'imdb'              ),
               ('Selfie',                       'selfie'            ),
               ('Tags',                         'tagstr'            ),
               ('Where did you hear of us?',    'how_find'          ),
               ('Application "essay"',          'main_text'         )

               ]

    df2 = df.rename(columns=dict(x for x in MAPPING))
    df3= df2[[x[1] for x in MAPPING]]
    return df3

## Show suckers that have value
## df_csv[['Email','Design']][df_csv['Design']!='']

def main(dry_run=False):
    import qshot.sql.events
    qshot.sql.events.NO_EVENTS2 = True
    from qshot.sql.model import Candidate
    candidates = Candidate.find()
    candidates = dict((c.code, c) for c in candidates)
##    for c in candidates:
##        code = '%s/%s' % (c.email, str(c.submitted).split(' ')[0])
##        c.code = code
##        print code
##    Candidate.commit()

    df_csv = get_csv_data()
    df_clean = cleanup_csv(df_csv)
    df_mapped = map_columns(df_csv)
    csvdata = sorted(df_mapped.to_dict('records'), key=lambda x: x['submitted'])

    print '-'*100
    exists,new = [], []
    for c in csvdata:
        ##for col in Candidate.columns():
        ##    if col not in c:
        ##        print 'Not in csv data:',col
        ##for col in c:
        ##    if col not in Candidate.columns():
        ##        print 'Not in db table:',col
        #if c['years_experience'] in ('',None):
        #    c['years_experience'] = -1
        if c['code'] in candidates:
            #print 'EXISTS', c['code']
            exists.append(c)
            continue#print 'EXISTS', c['code']
        else:
            print 'ADD CANDIDATE: ',c['code']

            c['email'] =  c['email'].lower()
            c['nationality'] =  c['nationality'].capitalize()

            if any([x in c['nationality'] for x in ('India','Armenia','Bosnia','Brazil',
                                                    'Canad','Egypt','Iran','Russia')]):
                c['category'] = 'Outside Europe'

            cand = Candidate(**c)
            if not dry_run:
                cand.add_to_session()
            new.append(cand)

    print '-'*100
    if exists:
        print 'Skipping %i previously imported candidates' % len(exists)

    if new:
        print 'Importing %i candidates' % len(new)
        if not dry_run:
            raw_input('Press any key to save changes')
            Candidate.commit()
        print 'Saved %i new candidates' % len(new)
		
        message = "Imported ' + str(len(new))  + ' new candidates into qshot from website."
        url = "https://chat.googleapis.com/v1/spaces/n0BaRAAAAAE/messages?key=AIzaSyDdI0hCZtE6vySjMm-WEfRq3CPzqKqqsHI&token=i9Cv8EqEF-jXLpUYCN8qbn85zVA6GspypE8X43zAdd8%3D"
		
        os.system('"C:\Python27\python.exe" "S:\pipeline\carl\qchat_bot\gchat_sendMsgToUrl.py" "' + message + '" "' + url + '"')
    else:
        print 'No new candidates'
    time.sleep(1)


if __name__=='__main__':
    main(dry_run=False)
    print 'Download selfies'
    import download_selfies
    download_selfies.main()
    print 'Done'
    time.sleep(2)










