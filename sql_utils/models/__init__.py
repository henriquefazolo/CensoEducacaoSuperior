from .base import Base
from .region import Region
from .state import State
from .census_year import CensusYear
from .academic_organization import AcademicOrganization
from .education_system import EducationSystem
from .cine_general_area import CineGeneralArea
from .academic_degree import AcademicDegree
from .teaching_modality import TeachingModality
from .ies import IES
from .course import Course
from .city import City
from .course_fact import CourseFact

__all__ = [
    "Base",
    "Region",
    "State",
    "CensusYear",
    "AcademicOrganization",
    "EducationSystem",
    "CineGeneralArea",
    'AcademicDegree',
    'TeachingModality',
    'IES',
    'Course',
    'City',
    'CourseFact'
]
