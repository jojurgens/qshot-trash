# -*- coding: utf-8-*-

"""
conda install -y jupyter
conda install -y sqlalchemy
conda install fire -y -c conda-forge
conda install -y -c conda-forge google-api-python-client
"""

# df['broader_category'] = df['category_slug'].str.split('/').str.get(0)
# df['created_at'] = pd.to_datetime(df['created_at'])



import sys
import pandas as pd
import numpy as np
CSV = (r'c:\qvisten_pipeline\qshot-dev\qshot\entities\candidate\scripts'
       r'\job-application-2018-01-29.csv')

sys.path.append(r'c:\qvisten_pipeline\qshot-dev')
_merge_func = lambda x: '/'.join([x[0].lower(), str(x[1]).split(' ')[0]])

def get_csv_data(filepath=CSV, remove_duplicates=True):
    df = pd.read_csv(filepath, encoding = 'utf8')
    #df[df['Name (Last)']=='Stillerud']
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

        #def _check_dupes():
        #    # just assert we did it correctly
        #    seen = []
        #    dupelist = {'1':[],'2':[]}
        #    data1 = df.to_dict(orient='records')
        #    for x in data1:
        #        if x['merge_column'] in seen:
        #            #print 'df1', x['merge_column']
        #            dupelist['1'].append(x['merge_column'])
        #        seen.append(x['merge_column'])
        #
        #    seen = []
        #    data2 = df2.to_dict(orient='records')
        #    for x in data2:
        #        if x['merge_column'] in seen:
        #            #print 'df2', x['merge_column']
        #            dupelist['2'].append(x['merge_column'])
        #        seen.append(x['merge_column'])
        #    assert len(dupelist['2'])==0
        #_check_dupes()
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
        return '#'.join(tags)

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
               ('Showreel',                     'url_showreel'      ),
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

    df = df_csv.rename(columns=dict(x for x in MAPPING))
    df2 = df[[x[1] for x in MAPPING]]
    return df2

# Show suckers that have value
#df_csv[['Email','Design']][df_csv['Design']!='']

if __name__=='__main__':
    import qshot.sql.events
    qshot.sql.events.NO_EVENTS2 = True
    from qshot.sql.model import Candidate
    candidates = Candidate.find()
##    for c in candidates:
##        greeting = ['Hi,\n','Hello,\n','Dear Sir/Madam,','Dear Sirs,'
##    #
##    #candidatedict = dict((x['code'], x) for x in df_mapped.to_dict('records'))
##    codes = []
##    dupefuckers = []
    for c in candidates:
        code = '%s/%s' % (c.email, str(c.submitted).split(' ')[0])
        c.code = code
        print code
    Candidate.commit()

    df_csv = get_csv_data()
    df_clean = cleanup_csv(df_csv)
    df_mapped = map_columns(df_csv)
    csvdata = sorted(df_mapped.to_dict('records'), key=lambda x: x['submitted'])


    csvdata = sorted(df_mapped.to_dict('records'), key=lambda x: x['submitted'])
    for c in csvdata:
        ##for col in Candidate.columns():
        ##    if col not in c:
        ##        print 'Not in csv data:',col
        ##for col in c:
        ##    if col not in Candidate.columns():
        ##        print 'Not in db table:',col
        print c['years_experience']
        #if c['years_experience'] in ('',None):
        #    c['years_experience'] = -1
        c['email'] =  c['email'].lower()
        c['nationality'] =  c['nationality'].capitalize()
        ##print c['nationality'], c['work_permit_eu'],c['work_permit_nor']
        if any([x in c['nationality'] for x in ('India','Armenia','Bosnia','Brazil','Canad','Egypt','Iran','Russia')]):
            c['category'] = 'Outside Europe'

        cand = Candidate(**c)
        if cand.tagstr:
            cand.tagstr+='#January2018'
        else:
            cand.tagstr+='January2018'
        cand.add_to_session()
    Candidate.commit()

# DELETE:
## [Candidate(code='rahul_patil', email='rahulpatil1@gmail.com', id=138),
##  Candidate(code='rahul_patil', email='rahulpatil1@gmail.com', id=139)]
##
### ------------------------------------------------------------------------------

##def get_sql_records():
##    # Read candidates from Qshot
##    from sqlalchemy import create_engine
##    from qshot import database_config
##    url = database_config._get('_mysql_url').split('/qshot')[0]+'/pfx_dw'
##    engine = create_engine(database_config._mysql_url)
##
##    df = pd.read_sql_query('SELECT * FROM Candidate WHERE retired=0', engine)
##
##    # Add a merge column to db records, so that we can weed out duplicates from csv list
##    # We might want to add this as a text key to the db table
##    df['ID'] = df[['email','submitted']].apply(_merge_func, axis=1)
##
##    # Replace numpy.NaN entries with empty string
##    df = df.astype(object).replace(np.nan, '')
##
##    return df
##
##sql = get_sql_records()
##
##csvdict = dict((x['ID'], x) for x in df_mapped.to_dict('records'))
##sqldict = dict((x['ID'], x) for x in sql.to_dict('records'))
##csvdict
##
##for key in csvdict.keys():
##    if key  in sqldict:
##        print key
# set code
##candidates = Candidate.find()
##candidatedict = dict((x['code'], x) for x in df_mapped.to_dict('records'))
##codes = []
##dupefuckers = []
##for c in candidates:
##    code = '%s/%s' % (c.email, str(c.submitted).split(' ')[0])
##    c.code = code
##Candidate.commit()
































"""

















##merged = pd.merge(df_csv, df_sql, on="email")




### Dupes in db
##recdupes = pd.concat(g for _, g in records.groupby("email") if len(g) > 1)
##dupe_ids = [x[0] for x in recdupes.groupby('id')['id'].unique()]


### Oh, just fuck this
##data2 = df2.to_dict(orient='records')
##data2 = dict(((x['Email'],x["Entry Date"].split(' ')[0]),x) for x in data2)
##
##for new in data2:
##	if data2['Email'] in records_by_email:
##		print data2['Email']
"""

