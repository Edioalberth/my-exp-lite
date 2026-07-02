import { Injectable } from '@angular/core';
import {
  Certification,
  CollaboratorCv,
  Course,
  CvImportDraft,
  ImportedFieldReview,
  ImportConfidence,
  Skill,
  Study,
} from '../models/collaborator-cv.model';

@Injectable({ providedIn: 'root' })
export class CvImportReviewService {
  buildReview(draft: CvImportDraft, current: CollaboratorCv): ImportedFieldReview[] {
    return [
      ...this.buildProvidedReview(draft),
      ...this.buildProfileReview(draft, current),
      ...this.buildEducationReview(draft, current),
      ...this.buildSkillsReview(draft, current),
      ...this.buildExperienceReview(draft, current),
    ];
  }

  private buildProvidedReview(draft: CvImportDraft): ImportedFieldReview[] {
    return draft.fields ?? [];
  }

  private buildProfileReview(draft: CvImportDraft, current: CollaboratorCv): ImportedFieldReview[] {
    const profile = draft.profile;

    if (!profile) {
      return [];
    }

    return [
      this.reviewValue('profile.name', 'Name', 'profile', current.name, profile.name, draft.metadata.confidence),
      this.reviewValue('profile.jobTitle', 'Job title', 'profile', current.jobTitle, profile.jobTitle, draft.metadata.confidence),
      this.reviewValue('profile.linkedIn', 'LinkedIn', 'profile', current.linkedIn, profile.linkedIn, draft.metadata.confidence),
      this.reviewValue('profile.gitHub', 'GitHub', 'profile', current.gitHub, profile.gitHub, draft.metadata.confidence),
      this.reviewValue('profile.biography', 'Biography', 'profile', current.biography, profile.biography, draft.metadata.confidence),
    ].filter((review): review is ImportedFieldReview => review !== undefined);
  }

  private buildEducationReview(draft: CvImportDraft, current: CollaboratorCv): ImportedFieldReview[] {
    const education = draft.education;

    if (!education) {
      return [];
    }

    return [
      ...this.reviewStudies(education.studies, current.education.studies, draft.metadata.confidence),
      ...this.reviewCertifications(
        education.certifications,
        current.education.certifications,
        draft.metadata.confidence,
      ),
      ...this.reviewCourses(education.courses, current.education.courses, draft.metadata.confidence),
    ];
  }

  private buildSkillsReview(draft: CvImportDraft, current: CollaboratorCv): ImportedFieldReview[] {
    const skills = draft.skills;

    if (!skills) {
      return [];
    }

    return [
      ...this.reviewSkills('skills.toolsAndTechnologies', 'Tool or technology', skills.toolsAndTechnologies, current.skills.toolsAndTechnologies, draft.metadata.confidence),
      ...this.reviewSkills('skills.languages', 'Language', skills.languages, current.skills.languages, draft.metadata.confidence),
      ...this.reviewSkills('skills.functionals', 'Functional skill', skills.functionals, current.skills.functionals, draft.metadata.confidence),
      ...this.reviewSkills('skills.personal', 'Personal skill', skills.personal, current.skills.personal, draft.metadata.confidence),
    ];
  }

  private buildExperienceReview(draft: CvImportDraft, current: CollaboratorCv): ImportedFieldReview[] {
    return (draft.professionalExperience ?? []).map((experience, index) => {
      const exists = current.professionalExperience.some(
        (currentExperience) =>
          this.normalize(currentExperience.company) === this.normalize(experience.company) &&
          this.normalize(currentExperience.startDate) === this.normalize(experience.startDate) &&
          this.normalize(currentExperience.endDate) === this.normalize(experience.endDate),
      );

      return {
        path: `professionalExperience.${index}`,
        label: experience.company,
        section: 'professionalExperience',
        currentValue: exists ? experience.company : undefined,
        importedValue: experience,
        confidence: draft.metadata.confidence,
        status: exists ? 'unchanged' : 'new',
      };
    });
  }

  private reviewStudies(
    imported: Study[] | undefined,
    current: Study[],
    confidence: ImportConfidence,
  ): ImportedFieldReview[] {
    return (imported ?? []).map((study, index) => {
      const exists = current.some(
        (currentStudy) =>
          this.normalize(currentStudy.degreeName) === this.normalize(study.degreeName) &&
          this.normalize(currentStudy.educationalCenter) === this.normalize(study.educationalCenter),
      );

      return this.reviewCollectionItem(`education.studies.${index}`, study.degreeName, 'education', exists, study, confidence);
    });
  }

  private reviewCertifications(
    imported: Certification[] | undefined,
    current: Certification[],
    confidence: ImportConfidence,
  ): ImportedFieldReview[] {
    return (imported ?? []).map((certification, index) => {
      const exists = current.some(
        (currentCertification) =>
          this.normalize(currentCertification.name) === this.normalize(certification.name) &&
          this.normalize(currentCertification.partner) === this.normalize(certification.partner),
      );

      return this.reviewCollectionItem(
        `education.certifications.${index}`,
        certification.name,
        'education',
        exists,
        certification,
        confidence,
      );
    });
  }

  private reviewCourses(
    imported: Course[] | undefined,
    current: Course[],
    confidence: ImportConfidence,
  ): ImportedFieldReview[] {
    return (imported ?? []).map((course, index) => {
      const exists = current.some(
        (currentCourse) =>
          this.normalize(currentCourse.name) === this.normalize(course.name) &&
          this.normalize(currentCourse.center) === this.normalize(course.center),
      );

      return this.reviewCollectionItem(`education.courses.${index}`, course.name, 'education', exists, course, confidence);
    });
  }

  private reviewSkills(
    path: string,
    label: string,
    imported: Skill[] | undefined,
    current: Skill[],
    confidence: ImportConfidence,
  ): ImportedFieldReview[] {
    return (imported ?? []).map((skill, index) => {
      const exists = current.some((currentSkill) => this.normalize(currentSkill.name) === this.normalize(skill.name));
      return this.reviewCollectionItem(`${path}.${index}`, `${label}: ${skill.name}`, 'skills', exists, skill, confidence);
    });
  }

  private reviewValue(
    path: string,
    label: string,
    section: ImportedFieldReview['section'],
    currentValue: string,
    importedValue: string | undefined,
    confidence: ImportConfidence,
  ): ImportedFieldReview | undefined {
    if (importedValue === undefined || importedValue.trim().length === 0) {
      return undefined;
    }

    return {
      path,
      label,
      section,
      currentValue,
      importedValue,
      confidence,
      status: this.classifyValue(currentValue, importedValue, confidence),
    };
  }

  private reviewCollectionItem(
    path: string,
    label: string,
    section: ImportedFieldReview['section'],
    exists: boolean,
    importedValue: unknown,
    confidence: ImportConfidence,
  ): ImportedFieldReview {
    return {
      path,
      label,
      section,
      currentValue: exists ? importedValue : undefined,
      importedValue,
      confidence,
      status: exists ? 'unchanged' : this.statusForMissingCurrent(confidence),
    };
  }

  private classifyValue(
    currentValue: string,
    importedValue: string,
    confidence: ImportConfidence,
  ): ImportedFieldReview['status'] {
    if (this.isEmpty(currentValue)) {
      return this.statusForMissingCurrent(confidence);
    }

    if (this.normalize(currentValue) === this.normalize(importedValue)) {
      return 'unchanged';
    }

    return confidence === 'low' ? 'ambiguous' : 'changed';
  }

  private statusForMissingCurrent(confidence: ImportConfidence): ImportedFieldReview['status'] {
    return confidence === 'low' ? 'ambiguous' : 'new';
  }

  private isEmpty(value: unknown): boolean {
    return value === undefined || value === null || (typeof value === 'string' && value.trim().length === 0);
  }

  private normalize(value: unknown): string {
    return String(value ?? '')
      .trim()
      .toLowerCase()
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/\s+/g, ' ');
  }
}
