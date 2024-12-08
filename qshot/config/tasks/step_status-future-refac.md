#  Status/Step futire refactor

Below is the design of two SQLAlchemy tables for `Status` and `Step`, including all settings for each type.

### Defining the Models

```python
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, create_engine
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()

class Project(Base):
    __tablename__ = 'projects'

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)
    code = Column(String, unique=True)

    # Relationships
    steps = relationship('Step', back_populates='project')
    statuses = relationship('Status', back_populates='project')

class Step(Base):
    __tablename__ = 'steps'

    id = Column(Integer, primary_key=True)
    code = Column(String, nullable=False)
    name = Column(String, nullable=False)
    icon = Column(String)
    weight = Column(Integer)
    substep = Column(Boolean, default=False)
    parent_step = Column(String)
    entity_type = Column(String, nullable=False)
    project_id = Column(Integer, ForeignKey('projects.id'))

    # Relationships
    project = relationship('Project', back_populates='steps')

class Status(Base):
    __tablename__ = 'statuses'

    id = Column(Integer, primary_key=True)
    code = Column(String, nullable=False)
    name = Column(String, nullable=False)
    icon = Column(String)
    weight = Column(Integer)
    project_id = Column(Integer, ForeignKey('projects.id'))

    # Relationships
    project = relationship('Project', back_populates='statuses')
```

**Explanation:**

- **`Project`**: Represents a project with `id`, `name`, and `code`. It has relationships to `Step` and `Status` via `steps` and `statuses`.
- **`Step`**:
  - **Columns**:
    - `id`: Primary key.
    - `code`: Unique code for the step.
    - `name`: Display name.
    - `icon`: Associated icon.
    - `weight`: Order in the pipeline.
    - `substep`: Indicates if it's a substep.
    - `parent_step`: Code of the parent step.
    - `entity_type`: Type of entity (e.g., `'Asset'`, `'Shot'`).
    - `project_id`: Foreign key linking to a project.
  - **Relationships**:
    - `project`: Back-populates to the `Project` model.
- **`Status`**:
  - **Columns**:
    - `id`: Primary key.
    - `code`: Unique code for the status.
    - `name`: Display name.
    - `icon`: Associated icon.
    - `weight`: Order or importance.
    - `project_id`: Foreign key linking to a project.
  - **Relationships**:
    - `project`: Back-populates to the `Project` model.

### Sample Code to Populate the Tables

Below is sample code to populate the tables with default values linked to a default project and then the steps and statuses for assets and shots on the project `sabeltann2`.

#### Creating Default Entries

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create an in-memory SQLite database for demonstration
engine = create_engine('sqlite:///:memory:')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

# Create the default project
default_project = Project(name='Default Project', code='default')
session.add(default_project)
session.commit()

# Default steps (example subset)
default_steps = [
    Step(code='design', name='Design', icon='qicons.qshot.design', weight=1, entity_type='Asset', project=default_project),
    Step(code='model', name='Model', icon='qicons.qshot.model', weight=2, entity_type='Asset', project=default_project),
    Step(code='rig', name='Rig', icon='qicons.qshot.rig', weight=3, entity_type='Asset', project=default_project),
    # Add more steps as needed
]

# Default statuses (example subset)
default_statuses = [
    Status(code='wtg', name='Waiting to Start', icon='qicons.qshot.waiting_to_start', weight=1, project=default_project),
    Status(code='rdy', name='Ready', icon='qicons.shotgun.rdy', weight=2, project=default_project),
    Status(code='ip', name='In Progress', icon='qicons.qshot.sg_ip_yellow', weight=3, project=default_project),
    Status(code='fin', name='Final', icon='qicons.shotgun.fin', weight=10, project=default_project),
    # Add more statuses as needed
]

# Add steps and statuses to the session
session.add_all(default_steps)
session.add_all(default_statuses)
session.commit()
```

#### Adding Project-Specific Entries for `sabeltann2`

```python
# Create the 'sabeltann2' project
sabeltann2_project = Project(name='Sabeltann 2', code='sabeltann2')
session.add(sabeltann2_project)
session.commit()

# Steps specific to 'sabeltann2' (Asset entity type)
sabeltann2_asset_steps = [
    Step(code='design', name='Design', icon='qicons.qshot.design', weight=1, entity_type='Asset', project=sabeltann2_project),
    Step(code='model', name='Model', icon='qicons.qshot.model', weight=2, entity_type='Asset', project=sabeltann2_project),
    Step(code='crowd', name='Crowd', icon='qicons.qshot.crowd', weight=3, entity_type='Asset', project=sabeltann2_project),
    Step(code='look', name='Look', icon='qicons.qshot.look', weight=4, entity_type='Asset', project=sabeltann2_project),
    # Add other steps as defined in 'sabeltann2.py'
]

# Steps specific to 'sabeltann2' (Shot entity type)
sabeltann2_shot_steps = [
    Step(code='editorial', name='Editorial', icon='qicons.qshot.editorial', weight=1, entity_type='Shot', project=sabeltann2_project),
    Step(code='animatic', name='Animatic', icon='qicons.qshot.animatic', weight=2, entity_type='Shot', project=sabeltann2_project),
    # Add other steps as defined in 'sabeltann2.py'
]

# Combine all steps
sabeltann2_steps = sabeltann2_asset_steps + sabeltann2_shot_steps

# Statuses specific to 'sabeltann2'
sabeltann2_statuses = [
    Status(code='wtg', name='Not Ready', icon='qicons.qshot.waiting_to_start', weight=1, project=sabeltann2_project),
    Status(code='hand', name='Handout', icon='qicons.qshot.handout', weight=2, project=sabeltann2_project),
    Status(code='rdy', name='Ready', icon='qicons.shotgun.rdy', weight=3, project=sabeltann2_project),
    Status(code='urg', name='Urgent', icon='qicons.qshot.urgent', weight=4, project=sabeltann2_project),
    # Add other statuses as defined in 'sabeltann2.py'
]

# Add steps and statuses to the session
session.add_all(sabeltann2_steps)
session.add_all(sabeltann2_statuses)
session.commit()
```

**Verification:**

To verify that the entries have been added correctly, you can query the database:

```python
# Query steps for 'sabeltann2' project
sabeltann2_steps_query = session.query(Step).filter(Step.project == sabeltann2_project).all()
for step in sabeltann2_steps_query:
    print(f"Project: {step.project.name}, Entity Type: {step.entity_type}, Step Code: {step.code}, Name: {step.name}")

# Query statuses for 'sabeltann2' project
sabeltann2_statuses_query = session.query(Status).filter(Status.project == sabeltann2_project).all()
for status in sabeltann2_statuses_query:
    print(f"Project: {status.project.name}, Status Code: {status.code}, Name: {status.name}")
```

---

By following this approach, you have designed two SQLAlchemy tables for `Status` and `Step`, included all settings for each type, and provided sample code to populate the tables with default values and project-specific configurations for `sabeltann2`.
