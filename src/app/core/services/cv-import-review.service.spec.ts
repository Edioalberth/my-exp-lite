import { TestBed } from '@angular/core/testing';
import { CollaboratorCv, CvImportDraft } from '../models/collaborator-cv.model';
import { CvImportReviewService } from './cv-import-review.service';

describe('CvImportReviewService', () => {
  let service: CvImportReviewService;

  beforeEach(() => {
    TestBed.configureTestingModule({});
    service = TestBed.inject(CvImportReviewService);
  });

  it('classifies an imported value for an empty current field as new', () => {
    const review = service.buildReview(
      draft({ profile: { linkedIn: 'https://linkedin.com/in/edioalberth' } }),
      collaborator({ linkedIn: '' }),
    );

    expect(review.find((item) => item.path === 'profile.linkedIn')?.status).toBe('new');
  });

  it('classifies a different imported value for an existing field as changed', () => {
    const review = service.buildReview(
      draft({ profile: { jobTitle: 'Solution Architect' } }),
      collaborator({ jobTitle: 'Developer' }),
    );

    expect(review.find((item) => item.path === 'profile.jobTitle')?.status).toBe('changed');
  });

  it('classifies the same normalized value as unchanged', () => {
    const review = service.buildReview(
      draft({ profile: { name: 'Jose Alvarez' } }),
      collaborator({ name: 'José Alvarez' }),
    );

    expect(review.find((item) => item.path === 'profile.name')?.status).toBe('unchanged');
  });

  it('ignores missing draft sections without producing review items', () => {
    expect(service.buildReview(draft({}), collaborator()).length).toBe(0);
  });

  it('deduplicates skills by normalized name', () => {
    const review = service.buildReview(
      draft({ skills: { toolsAndTechnologies: [{ name: ' angular ', level: 80 }] } }),
      collaborator({ skills: { ...baseSkills(), toolsAndTechnologies: [{ name: 'Angular', level: 90 }] } }),
    );

    expect(review.find((item) => item.path === 'skills.toolsAndTechnologies.0')?.status).toBe('unchanged');
  });
});

function draft(value: Partial<CvImportDraft>): CvImportDraft {
  return {
    metadata: {
      sourceFileName: 'sample-cv.pdf',
      confidence: 'high',
      warnings: [],
    },
    ...value,
  };
}

function collaborator(value: Partial<CollaboratorCv> = {}): CollaboratorCv {
  return {
    id: 20511,
    email: 'edioalberth.garcia@soprasteria.com',
    employeeNumber: '20511',
    name: 'Edioalberth',
    surname: 'GARCIA ALVAREZ',
    displayName: 'Edioalberth Garcia Alvarez',
    jobTitle: 'Collaborator',
    agencyName: 'AI Week Training',
    location: 'MADRID MANOTERAS 48',
    divisionName: 'AI Week Demo',
    linkedIn: '',
    gitHub: '',
    biography: '',
    completion: 10,
    education: {
      studies: [],
      certifications: [],
      courses: [],
    },
    skills: baseSkills(),
    professionalExperience: [],
    ...value,
  };
}

function baseSkills(): CollaboratorCv['skills'] {
  return {
    toolsAndTechnologies: [],
    languages: [],
    functionals: [],
    personal: [],
  };
}
