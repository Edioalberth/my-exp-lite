import { BackendCvDraft, CvImportResult } from '../models/collaborator-cv.model';

/**
 * Converts a backend CV draft into a frontend CvImportResult shape.
 * Maps backend draft fields to frontend model with strict nullability and type handling.
 */
export function convertBackendDraftToImportResult(
  draft: BackendCvDraft | null | undefined,
): CvImportResult {
  if (!draft) {
    return {};
  }

  const result: CvImportResult = {};

  // Map profile
  if (draft.profile) {
    const name = normalizeNullableString(draft.profile.name);
    const jobTitle = normalizeNullableString(draft.profile.jobTitle);
    const linkedIn = normalizeNullableString(draft.profile.linkedIn);
    const gitHub = normalizeNullableString(draft.profile.gitHub);
    const biography = normalizeNullableString(draft.profile.biography);

    if (name) {
      result.name = name;
    }
    if (jobTitle) {
      result.jobTitle = jobTitle;
    }
    if (linkedIn) {
      result.linkedIn = linkedIn;
    }
    if (gitHub) {
      result.gitHub = gitHub;
    }
    if (biography) {
      result.biography = biography;
    }
  }

  // Map education
  if (draft.education) {
    result.education = {
      studies: normalizeStudies(draft.education.studies),
      certifications: normalizeCertifications(draft.education.certifications),
      courses: normalizeCourses(draft.education.courses),
    };
  }

  // Map skills
  if (draft.skills) {
    result.skills = {
      toolsAndTechnologies: normalizeSkills(draft.skills.toolsAndTechnologies),
      languages: normalizeSkills(draft.skills.languages),
      functionals: normalizeSkills(draft.skills.functionals),
      personal: normalizeSkills(draft.skills.personal),
    };
  }

  // Map professional experience
  if (draft.professionalExperience && Array.isArray(draft.professionalExperience)) {
    result.professionalExperience = draft.professionalExperience
      .map((exp, idx) => ({
        id: exp['id'] || Date.now() + idx,
        company: exp['company'] || '',
        startDate: exp['startDate'] || '',
        endDate: exp['endDate'] || '',
        projects: normalizeProjects(exp['projects']),
      }))
      .filter((exp) => exp.company.trim());
  }

  return result;
}

function normalizeStudies(
  items: Record<string, any>[] | undefined,
): Array<{
  id: number;
  degreeName: string;
  educationalCenter: string;
  level: string;
  finishDate: string;
}> {
  if (!Array.isArray(items)) return [];
  return items
    .filter((item): item is Record<string, any> => item && typeof item === 'object')
    .map((item, idx) => ({
      id: item['id'] || Date.now() + idx,
      degreeName: item['degreeName'] || item['degree_name'] || '',
      educationalCenter: item['educationalCenter'] || item['educational_center'] || '',
      level: item['level'] || item['studiesLevel'] || '',
      finishDate: item['finishDate'] || item['finish_date'] || '',
    }))
    .filter((s) => s.degreeName.trim());
}

function normalizeCertifications(
  items: Record<string, any>[] | undefined,
): Array<{
  id: number;
  name: string;
  partner: string;
  center: string;
  acquireDate: string;
  expiredDate: string;
  validated: boolean;
}> {
  if (!Array.isArray(items)) return [];
  return items
    .filter((item): item is Record<string, any> => item && typeof item === 'object')
    .map((item, idx) => ({
      id: item['id'] || Date.now() + idx,
      name: item['name'] || item['certificateName'] || '',
      partner: item['partner'] || item['partnerName'] || '',
      center: item['center'] || '',
      acquireDate: item['acquireDate'] || item['acquire_date'] || '',
      expiredDate: item['expiredDate'] || item['expired_date'] || '',
      validated: item['validated'] ?? false,
    }))
    .filter((c) => c.name.trim());
}

function normalizeCourses(
  items: Record<string, any>[] | undefined,
): Array<{
  id: number;
  name: string;
  center: string;
  finishDate: string;
  hours: number;
  typology: string;
}> {
  if (!Array.isArray(items)) return [];
  return items
    .filter((item): item is Record<string, any> => item && typeof item === 'object')
    .map((item, idx) => ({
      id: item['id'] || Date.now() + idx,
      name: item['name'] || item['courseName'] || '',
      center: item['center'] || item['educationalCenter'] || '',
      finishDate: item['finishDate'] || item['finish_date'] || '',
      hours: item['hours'] || item['hoursAmount'] || 0,
      typology: item['typology'] || '',
    }))
    .filter((c) => c.name.trim());
}

function normalizeSkills(
  items: Record<string, any>[] | undefined,
): Array<{ name: string; level: number }> {
  if (!Array.isArray(items)) return [];
  return items
    .filter((item): item is Record<string, any> => item && typeof item === 'object')
    .map((item) => ({
      name: item['name'] || '',
      level: parseFloat(item['level']) || 0,
    }))
    .filter((s) => s.name.trim())
    .slice(0, 50);
}

function normalizeProjects(
  items: Record<string, any>[] | undefined,
): Array<{
  id: number;
  project: string;
  client: string;
  sector: string;
  role: string;
  responsibilities: string[];
  technologies: string[];
  startDate: string;
  endDate: string;
}> {
  if (!Array.isArray(items)) return [];
  return items
    .filter((item): item is Record<string, any> => item && typeof item === 'object')
    .map((item, idx) => ({
      id: item['id'] || Date.now() + idx,
      project: item['project'] || item['name'] || '',
      client: item['client'] || '',
      sector: item['sector'] || '',
      role: item['role'] || item['functions'] || '',
      responsibilities: normalizeStringArray(item['responsibilities']),
      technologies: normalizeStringArray(item['technologies']),
      startDate: item['startDate'] || item['start_date'] || '',
      endDate: item['endDate'] || item['end_date'] || '',
    }))
    .filter((p) => p.project.trim());
}

function normalizeStringArray(value: any): string[] {
  if (Array.isArray(value))
    return value
      .filter((v) => typeof v === 'string')
      .map((v) => v.trim())
      .filter((v) => v);
  if (typeof value === 'string')
    return value
      .split(',')
      .map((v) => v.trim())
      .filter((v) => v);
  return [];
}

function normalizeNullableString(value: unknown): string | null {
  if (typeof value !== 'string') {
    return null;
  }

  const normalized = value.trim();
  return normalized.length > 0 ? normalized : null;
}
