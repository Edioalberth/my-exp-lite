import { Injectable } from '@angular/core';
import { CollaboratorCv, CvImportResult } from '../models/collaborator-cv.model';

@Injectable({ providedIn: 'root' })
export class CvImportService {
  async extractFromDocument(fileName: string, current: CollaboratorCv): Promise<CvImportResult> {
    await new Promise((resolve) => setTimeout(resolve, 700));

    return {
      education: {
        ...current.education,
        certifications: [
          ...current.education.certifications,
          {
            id: Date.now(),
            name: 'GitHub Copilot Fundamentals for Developers',
            partner: 'GitHub',
            center: 'AI Week Training',
            acquireDate: '2026/06',
            expiredDate: 'No expiry',
            validated: false,
          },
        ],
      },
      skills: {
        ...current.skills,
        toolsAndTechnologies: [
          ...current.skills.toolsAndTechnologies,
          { name: 'GitHub Copilot', level: 86 },
          { name: 'AI-assisted CV onboarding', level: 78 },
        ],
      },
      professionalExperience: [
        ...current.professionalExperience,
        {
          id: Date.now() + 1,
          company: 'Sopra Steria',
          startDate: '2026/06',
          endDate: '2026/06',
          projects: [
            {
              id: Date.now() + 2,
              project: `Imported CV analysis: ${fileName || 'personal-cv.pdf'}`,
              client: 'Internal',
              sector: 'Technology',
              role: current.jobTitle,
              responsibilities: [
                'Reviewed imported curriculum content before applying it to the collaborator profile.',
                'Mapped detected certifications, skills, and project experience into structured CV sections.',
              ],
              technologies: ['Angular', 'Angular Material', 'Mock AI Extraction'],
              startDate: '2026/06',
              endDate: '2026/06',
            },
          ],
        },
      ],
    };
  }
}
