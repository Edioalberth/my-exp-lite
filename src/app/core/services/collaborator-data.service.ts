import { Injectable, signal } from '@angular/core';
import rawCvData from '../../../assets/mock/full-cv.json';
import { mapCollaborator } from '../mappers/collaborator-cv.mapper';
import {
  Certification,
  CollaboratorCv,
  Course,
  CvImportResult,
  ExperienceEntry,
  RawCvResponse,
  Study,
} from '../models/collaborator-cv.model';

@Injectable({ providedIn: 'root' })
export class CollaboratorDataService {
  private readonly rawCollaborators = (rawCvData as RawCvResponse).item_list;
  private readonly collaborators = signal<CollaboratorCv[]>(
    this.rawCollaborators.map(mapCollaborator),
  );
  private readonly selectedId = signal<number>(this.rawCollaborators[0].userProfileId);

  readonly selectedCollaborator = signal(this.collaborators()[0]);

  constructor() {
    this.syncSelected();
  }

  getAll(): CollaboratorCv[] {
    return this.collaborators();
  }

  selectCollaborator(id: number): void {
    this.selectedId.set(id);
    this.syncSelected();
  }

  selectByCredentials(email: string, password: string): CollaboratorCv | undefined {
    const normalizedEmail = email.trim().toLowerCase();
    const match = this.rawCollaborators.find(
      (collaborator) =>
        collaborator.email.toLowerCase() === normalizedEmail && collaborator.password === password,
    );

    if (!match) {
      return undefined;
    }

    this.selectCollaborator(match.userProfileId);
    return this.selectedCollaborator();
  }

  updateProfile(
    profile: Pick<CollaboratorCv, 'name' | 'jobTitle' | 'gitHub' | 'linkedIn' | 'biography'>,
  ): void {
    this.patchSelected({
      ...profile,
      displayName: profile.name,
    });
  }

  addStudy(study: Omit<Study, 'id'>): void {
    const collaborator = this.selectedCollaborator();
    this.patchSelected({
      education: {
        ...collaborator.education,
        studies: [...collaborator.education.studies, { ...study, id: Date.now() }],
      },
    });
  }

  addCertification(certification: Omit<Certification, 'id'>): void {
    const collaborator = this.selectedCollaborator();
    this.patchSelected({
      education: {
        ...collaborator.education,
        certifications: [
          ...collaborator.education.certifications,
          { ...certification, id: Date.now() },
        ],
      },
    });
  }

  addCourse(course: Omit<Course, 'id'>): void {
    const collaborator = this.selectedCollaborator();
    this.patchSelected({
      education: {
        ...collaborator.education,
        courses: [...collaborator.education.courses, { ...course, id: Date.now() }],
      },
    });
  }

  addExperience(experience: Omit<ExperienceEntry, 'id'>): void {
    const collaborator = this.selectedCollaborator();
    this.patchSelected({
      professionalExperience: [
        ...collaborator.professionalExperience,
        { ...experience, id: Date.now() },
      ],
    });
  }

  applyImport(result: CvImportResult): void {
    const collaborator = this.selectedCollaborator();
    const importedName = result.name ?? collaborator.name;

    this.patchSelected({
      name: importedName,
      displayName: importedName,
      jobTitle: result.jobTitle ?? collaborator.jobTitle,
      linkedIn: result.linkedIn ?? collaborator.linkedIn,
      gitHub: result.gitHub ?? collaborator.gitHub,
      biography: result.biography ?? collaborator.biography,
      education: result.education ?? collaborator.education,
      skills: result.skills ?? collaborator.skills,
      professionalExperience: result.professionalExperience ?? collaborator.professionalExperience,
      completion: Math.min(100, collaborator.completion + 5),
    });
  }

  private patchSelected(patch: Partial<CollaboratorCv>): void {
    const id = this.selectedId();
    const updated = this.collaborators().map((collaborator) =>
      collaborator.id === id ? { ...collaborator, ...patch } : collaborator,
    );

    this.collaborators.set(updated);
    this.syncSelected();
  }

  private syncSelected(): void {
    const selected = this.collaborators().find(
      (collaborator) => collaborator.id === this.selectedId(),
    );
    this.selectedCollaborator.set(selected ?? this.collaborators()[0]);
  }
}
