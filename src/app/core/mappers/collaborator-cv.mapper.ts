import {
  Certification,
  CollaboratorCv,
  Course,
  ExperienceEntry,
  RawCertification,
  RawCollaborator,
  RawCourse,
  RawProfessionalExperience,
  RawProject,
  RawStudy,
  Skill,
  Study,
} from '../models/collaborator-cv.model';

export function mapCollaborator(raw: RawCollaborator): CollaboratorCv {
  return {
    id: raw.userProfileId,
    email: raw.email,
    employeeNumber: raw.employeeNumber,
    name: raw.name,
    surname: raw.surname,
    displayName: `${raw.name} ${titleCase(raw.surname)}`,
    jobTitle: raw.profileList[0]?.name ?? 'Collaborator',
    agencyName: raw.agencyName,
    location: raw.location,
    divisionName: raw.divisionName,
    linkedIn: raw.linkedIn ?? '',
    gitHub: `https://github.com/${raw.name.toLowerCase()}.${raw.surname.split(' ')[0].toLowerCase()}`,
    biography: raw.description,
    completion: raw.percentageOfCvCompleted,
    education: {
      studies: raw.studies.map(mapStudy),
      certifications: raw.certifications.map(mapCertification),
      courses: raw.courses.map(mapCourse),
    },
    skills: {
      toolsAndTechnologies: toSkills(raw.technologies, 88),
      languages: toSkills(raw.languages, 82),
      functionals: toSkills(raw.functionals, 78),
      personal: toSkills(raw.personalSkills, 84),
    },
    professionalExperience: raw['professional-experience'].map(mapExperience),
  };
}

function mapStudy(raw: RawStudy): Study {
  return {
    id: raw.id,
    degreeName: raw.degreeName,
    educationalCenter: raw.educationalCenter,
    level: raw.studiesLevel.name_es ?? raw.studiesLevel.name,
    finishDate: raw.finishDate,
  };
}

function mapCertification(raw: RawCertification): Certification {
  return {
    id: raw.id,
    name: raw.certificateName,
    partner: raw.partnerName,
    center: raw.center ?? 'N/A',
    acquireDate: raw.acquireDate,
    expiredDate: raw.expiredDate ?? 'No expiry',
    validated: raw.validated,
  };
}

function mapCourse(raw: RawCourse): Course {
  return {
    id: raw.id,
    name: raw.courseName,
    center: raw.educationalCenter,
    finishDate: raw.finishDate,
    hours: raw.hoursAmount,
    typology: raw.typology,
  };
}

function mapExperience(raw: RawProfessionalExperience): ExperienceEntry {
  return {
    id: raw.id,
    company: raw.company,
    startDate: raw.startDate,
    endDate: raw.endDate,
    projects: raw.projects.map(mapProject),
  };
}

function mapProject(raw: RawProject) {
  return {
    id: raw.id,
    project: raw.name,
    client: raw.client.name,
    sector: raw.sector.name_es ?? raw.sector.name,
    role: raw.role,
    responsibilities: splitLines(raw.functions),
    technologies: splitLines(raw.technologies),
    startDate: raw.startDate,
    endDate: raw.endDate,
  };
}

function toSkills(values: string[], base: number): Skill[] {
  return values.map((value, index) => ({
    name: value.trim(),
    level: Math.max(55, Math.min(98, base - index * 5)),
  }));
}

function splitLines(value: string): string[] {
  return value
    .split('\n')
    .map((item) => item.trim())
    .filter(Boolean);
}

function titleCase(value: string): string {
  return value
    .toLowerCase()
    .split(' ')
    .map((part) => `${part.charAt(0).toUpperCase()}${part.slice(1)}`)
    .join(' ');
}
