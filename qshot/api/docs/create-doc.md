## Api Create 


It is very smart to use an SQLite database while trying out things, so we don't mess up the real database.
```python
    import sys
    sys.argv.append('-sqlite')
```


## Create a project

The following values are required when creating a project:

* `code`: The project code - usually equivalent to the project root folder on disk.  
  - This can only contain lowercase letters, numbers, and underscores. 
  - Once the code has been set on a project, it should NOT be changed unless you really know what you're doing

* `name`: The project's name - the none-technical and pretty name used for gui display.  
  - Can contain spaces, ÆØÅ. etc. 
  - If not provided the code will be used. 
  - Unlike code, the name value can be changed at any point.

* `department` - The department the project belongs to:
   - **1** = Drift
   - **2** = Drama
   - **3** = Xtnd
   - **4** = Games (sic)
- `status` - The project status:
   - Active
   - On Hold
   - Done
   - a few others but this needs to be standardized.
* project_type: The project type:
  * Commercial
  * Feature Film
  * Short Film
  * Admin
  * Qvisten
  * Others that see less use: Pitch/Development, Design, Illustration, Misc, Music Video, Promotion, Reversioning, Stills, Tv Series, Web/App, Qore

```python
    from qshot.api import create_project
    prj = create_project(
        code='test_project',
        name='Test Project',
        department=2,
        status='active',
        project_type='Feature Film',
        commit=True, # Commit the project to the database right away
        return_type='entity'
    )
```
All the `create` functions take any column from the database table as a keyword argument.
This means you can set any column value when creating a project, shot, asset, etc.

`return_type` can be *'record'* (default - an SqlAlchemy object), *'entity'* (a `qshot.api.ProjectEntity` object),
 *'dict'* or  *'id'*.

 `commit` can be set to `False` if you want to do more stuff before committing the object to the database. Read the SqlAlchemy documentation for more info on this.


## Create a sequence with a couple of shots
Add a sequence with a few shots to the project you just created

```python
    from qshot.api import create_sequence, create_shot
    seq = create_sequence(
        code = 'seq01', project=prj, title='My first sequence'
    )
    shot01 = create_shot(code = 'shot01', sequence=seq, cut_in=1001, cut_out=1100)
    shot02 = create_shot(code = 'shot02', sequence=seq, cut_in=1101, cut_out=1270)
    shot03 = create_shot(code = 'shot03', sequence=seq, cut_in=1271, cut_out=1335)
```

### Searching
Now that we have a few records in the database, we can search for them...

For example, we can simply search for a project by its name or code:

```python
    from qshot.api import find
    prj = find('Project', code='test_project')
    prj = find('Project', name='Test Project')
```

When searching for entities that belong to a project, such as shots, assets, etc,
you should alway include the project in the search. Otherwise, you might
get every shot named s001 from every movie in Qshot's database.:

```python
    shot = find('Shot', code='shot01', project=prj)
    shot = find('Shot', code='shot01', project=prj.id)
    shot = find(
            'Shot', code='shot01',
            project={'type':'Project', 'code':'test_project', 'id':prj.id}
    )
```
