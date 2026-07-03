export interface RawCvResponse {
  paging: RawPaging;
  item_list: RawCollaborator[];
}

export interface RawPaging {
  page_number: number;
  page_size: number;
  total_number_of_records: number;
  total_number_of_pages: number;
  has_next_page: boolean;
  has_previous_page: boolean;
}

export interface RawNameEntity {
  id: number;
  name: string;
  name_en?: string | null;
  name_es?: string | null;
  name_fr?: string | null;
}

export interface RawProfile extends RawNameEntity {
  createdDate: number;
  modifiedDate: number;
  nameEn?: string | null;
  nameFr?: string | null;
}

export interface RawCollaborator {
  userProfileId: number;
  email: string;
  password: string;
  name: string;
  surname: string;
  agencyName: string;
  location: string;
  profileList: RawProfile[];
  description: string;
  linkedIn?: string;
  employeeNumber: string;
  languages: string[];
  functionals: string[];
  technologies: string[];
  personalSkills: string[];
  percentageOfCvCompleted: number;
  divisionName: string;
  divisionNumber: string;
  studies: RawStudy[];
  certifications: RawCertification[];
  courses: RawCourse[];
  'professional-experience': RawProfessionalExperience[];
}

export interface RawStudy {
  id: number;
  degreeName: string;
  educationalCenter: string;
  specialization: string | null;
  studiesLevel: RawNameEntity & { isUniversityGrade: boolean };
  finishDate: string;
}

export interface RawCertification {
  id: number;
  certificateName: string;
  center: string | null;
  acquireDate: string;
  expiredDate: string | null;
  validated: boolean;
  partnerName: string;
}

export interface RawCourse {
  id: number;
  educationalCenter: string;
  courseName: string;
  finishDate: string;
  hoursAmount: number;
  typology: string;
}

export interface RawProfessionalExperience {
  id: number;
  company: string;
  startDate: string;
  endDate: string;
  projects: RawProject[];
}

export interface RawProject {
  id: number;
  name: string;
  functions: string;
  role: string;
  technologies: string;
  startDate: string;
  endDate: string;
  client: { name: string };
  sector: RawNameEntity;
}

export interface CollaboratorCv {
  id: number;
  email: string;
  employeeNumber: string;
  name: string;
  surname: string;
  displayName: string;
  jobTitle: string;
  agencyName: string;
  location: string;
  divisionName: string;
  linkedIn: string;
  gitHub: string;
  biography: string;
  completion: number;
  education: EducationSection;
  skills: SkillsSection;
  professionalExperience: ExperienceEntry[];
}

export interface EducationSection {
  studies: Study[];
  certifications: Certification[];
  courses: Course[];
}

export interface Study {
  id: number;
  degreeName: string;
  educationalCenter: string;
  level: string;
  finishDate: string;
}

export interface Certification {
  id: number;
  name: string;
  partner: string;
  center: string;
  acquireDate: string;
  expiredDate: string;
  validated: boolean;
}

export interface Course {
  id: number;
  name: string;
  center: string;
  finishDate: string;
  hours: number;
  typology: string;
}

export interface SkillsSection {
  toolsAndTechnologies: Skill[];
  languages: Skill[];
  functionals: Skill[];
  personal: Skill[];
}

export interface Skill {
  name: string;
  level: number;
}

export interface ExperienceEntry {
  id: number;
  company: string;
  startDate: string;
  endDate: string;
  projects: ProjectExperience[];
}

export interface ProjectExperience {
  id: number;
  project: string;
  client: string;
  sector: string;
  role: string;
  responsibilities: string[];
  technologies: string[];
  startDate: string;
  endDate: string;
}

export interface BackendCvProfileDraft {
  name: string | null;
  jobTitle: string | null;
  linkedIn: string | null;
  gitHub: string | null;
  biography: string | null;
}

export interface BackendCvEducationDraft {
  studies: Record<string, any>[];
  certifications: Record<string, any>[];
  courses: Record<string, any>[];
}

export interface BackendCvSkillsDraft {
  toolsAndTechnologies: Record<string, any>[];
  languages: Record<string, any>[];
  functionals: Record<string, any>[];
  personal: Record<string, any>[];
}

export interface BackendCvDraft {
  profile: BackendCvProfileDraft | null;
  education: BackendCvEducationDraft | null;
  skills: BackendCvSkillsDraft | null;
  professionalExperience: Record<string, any>[] | null;
}

export interface CvTextExtractionResult {
  file_name: string;
  content_type: string;
  character_count: number;
  preview: string;
  warnings: string[];
  draft: BackendCvDraft | null;
}

export type ImportConfidence = 'high' | 'medium' | 'low';

export type ImportReviewStatus = 'new' | 'changed' | 'unchanged' | 'ambiguous';

export interface ImportMetadata {
  sourceFileName: string;
  confidence: ImportConfidence;
  warnings: string[];
}

export interface ImportedProfileDraft {
  name?: string;
  jobTitle?: string;
  linkedIn?: string;
  gitHub?: string;
  biography?: string;
}

export interface ImportedFieldReview {
  path: string;
  label: string;
  section: 'profile' | 'education' | 'skills' | 'professionalExperience';
  currentValue: unknown;
  importedValue: unknown;
  confidence: ImportConfidence;
  status: ImportReviewStatus;
  sourceSnippet?: string;
  warnings?: string[];
}

export interface CvImportDraft {
  profile?: ImportedProfileDraft;
  education?: Partial<EducationSection>;
  skills?: Partial<SkillsSection>;
  professionalExperience?: ExperienceEntry[];
  metadata: ImportMetadata;
  fields?: ImportedFieldReview[];
}

export interface CollaboratorImportPatch {
  profile?: Partial<
    Pick<CollaboratorCv, 'name' | 'jobTitle' | 'linkedIn' | 'gitHub' | 'biography'>
  >;
  education?: Partial<EducationSection>;
  skills?: Partial<SkillsSection>;
  professionalExperience?: ExperienceEntry[];
  reviewedFields: ImportedFieldReview[];
}

export type CvImportResult = Partial<
  Pick<
    CollaboratorCv,
    | 'name'
    | 'jobTitle'
    | 'linkedIn'
    | 'gitHub'
    | 'biography'
    | 'education'
    | 'skills'
    | 'professionalExperience'
  >
>;
