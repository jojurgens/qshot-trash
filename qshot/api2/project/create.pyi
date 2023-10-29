from datetime import date
from typing import Optional, List, Any
from qshot.sql.model import *
from qshot.sql.users_projects import Project, User
from qshot.sql.users_projects import (
        Project, User, Department, Role, Position, Client, Computer, ProjectCost,
        Software, SoftwareAssignment, Service, UserService, ProjectService
    ) # type: ignore
from qshot.sql.model_task import Task, TaskGroup, TaskGroupDefault, TaskWork, TidsBiffen, Work
from qshot.api2 import ProjectEntity

def create_project(
    code: str,                         # The unique identifier or code for the project.
    name: str = '',                    # The human-readable name of the project.

    brand: str = '',                   # Brand associated with the project.
    campaign: str = '',                # Campaign name associated with the project.
    project_type: str = '',            # The type or category of the project.
    technique: str = '',               # Technique used in the project, e.g., '2D', '3D', 'Stop-Motion'.
    status: str = '',                  # Current status of the project, e.g., 'Active', 'Completed'.
    stage: str = '',                   # Current stage of production, e.g., 'Pre-Production', 'Post-Production'.
    description: str = '',             # Detailed description of the project.
    tag_str: str = '',                 # String of tags associated with the project.
    properties: str = '',              # Additional properties or metadata related to the project.
    department: int = 0,               # Department ID related to the project.
    fm: Optional[int] = None,          # ID from FileMaker system, if integrated.
    tb: Optional[int] = None,          # ID from TidsBanken system, if integrated.
    qshot: bool = False,               # Boolean indicating if the project is a "Quick Shot" or similar feature.
    start_date: Optional[date] = None, # The starting date of the project.
    due_date: Optional[date] = None,   # Expected completion date for the project.
    year: int = date.today().year,     # Year of project initiation or release.
    agency: str = '',                  # Agency associated with the project.
    pitch: Optional[bool] = None,      # Boolean indicating if this is a pitch project.
    resolution: str = '',              # Resolution specifications of the project, e.g., '1080p', '4K'.
    fps: Optional[int] = None,         # Frames per second, indicating the frame rate of the project.
    path_root: str = '',               # Root directory or path where project files are stored.
    path_unc: str = '',
    path_template: float = 2020.0,
    path_movie: str = '',
    path_online: str = '',
    path_offline: str = '',
    path_root_exists: bool = False,
    path_movie_exists: bool = False,
    url: str = '',
    assetfiles: Optional[List[Assetfile]] = None,
    assets: Optional[List[Asset]] = None,
    columnschemas: Optional[List[ColumnSchema]] = None,
    created_by: Optional[User] = None,
    created_by_id: Optional[int] = None,
    customcolumns: Optional[List[CustomColumn]] = None,
    cutitems: Optional[List[CutItem]] = None,
    cutlists: Optional[List[Cutlist]] = None,
    dconfig: Optional[List[Config]] = None,
    medias: Optional[List[Media]] = None,
    movies: Optional[List[Movie]] = None,
    notes: Optional[List[Note]] = None,
    playitems: Optional[List[PlayItem]] = None,
    playlists: Optional[List[Playlist]] = None,
    positions: Optional[List[Position]] = None,
    project_costs: Optional[List[ProjectCost]] = None,
    projectfiles: Optional[List[ProjectFile]] = None,
    publishevents: Optional[List[PublishEvent]] = None,
    scenes: Optional[List[Scene]] = None,
    sequences: Optional[List[Sequence]] = None,
    services: Optional[List[Service]] = None,
    shotgroups: Optional[List[Shotgroup]] = None,
    shots: Optional[List[Shot]] = None,
    slates: Optional[List[Slate]] = None,
    smlightsetups: Optional[List[SmLightSetup]] = None,
    stuffs: Optional[List[Stuff]] = None,
    takes: Optional[List[Take]] = None,
    taskgroups: Optional[List[TaskGroup]] = None,
    tasks: Optional[List[Task]] = None,
    taskworks: Optional[List[TaskWork]] = None,
    updated_by: Optional[User] = None,
    updated_by_id: Optional[int] = None,
    versions: Optional[List[Version]] = None,
    schemacolumndefaults: Optional[List[SchemaColumnDefault]] = None,

    add_to_session: bool = True,                # Add the project to the current SqlAlchemy session.
    force: bool = False,                        # Force creation without certain validations.
    commit: bool = True,                        # Commit the creation to the database.
    return_type: str = 'record',                # The format/type of the return value.
    **kwargs: Any                               # Additional keyword arguments.
) -> Project | ProjectEntity | dict : ...

def create_default_project():
	 pass