import { NgTemplateOutlet } from '@angular/common';
import { Component, computed, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatChipsModule } from '@angular/material/chips';
import { MatDividerModule } from '@angular/material/divider';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatTabsModule } from '@angular/material/tabs';
import { CollaboratorDataService } from '../../core/services/collaborator-data.service';
import { CvImportService } from '../../core/services/cv-import.service';
import { CvImportResult } from '../../core/models/collaborator-cv.model';

@Component({
  selector: 'app-cv',
  imports: [
    NgTemplateOutlet,
    ReactiveFormsModule,
    MatButtonModule,
    MatCardModule,
    MatChipsModule,
    MatDividerModule,
    MatFormFieldModule,
    MatIconModule,
    MatInputModule,
    MatProgressBarModule,
    MatProgressSpinnerModule,
    MatTabsModule,
  ],
  template: `
    <mat-card appearance="outlined" class="cv-card">
      <mat-tab-group mat-stretch-tabs="false" mat-align-tabs="start">
        <mat-tab label="EDUCATION">
          <section class="tab-panel education-grid">
            <div>
              <h2>Studies</h2>
              @for (study of collaborator().education.studies; track study.id) {
                <article class="line-item">
                  <strong>{{ study.degreeName }}</strong>
                  <span>{{ study.educationalCenter }} · {{ study.level }} · {{ study.finishDate }}</span>
                </article>
              }
            </div>

            <div>
              <h2>Certifications</h2>
              @for (certification of collaborator().education.certifications; track certification.id) {
                <article class="line-item">
                  <strong>{{ certification.name }}</strong>
                  <span>{{ certification.partner }} · {{ certification.acquireDate }} · {{ certification.expiredDate }}</span>
                </article>
              } @empty {
                <p class="muted">No certifications yet.</p>
              }
            </div>

            <div>
              <h2>Courses</h2>
              @for (course of collaborator().education.courses; track course.id) {
                <article class="line-item">
                  <strong>{{ course.name }}</strong>
                  <span>{{ course.center }} · {{ course.hours }}h · {{ course.typology }}</span>
                </article>
              } @empty {
                <p class="muted">No courses yet.</p>
              }
            </div>

            <form [formGroup]="educationForm" class="add-form" (ngSubmit)="addCourse()">
              <h2>Add course</h2>
              <mat-form-field appearance="outline">
                <mat-label>Course</mat-label>
                <input matInput formControlName="name" />
              </mat-form-field>
              <mat-form-field appearance="outline">
                <mat-label>Center</mat-label>
                <input matInput formControlName="center" />
              </mat-form-field>
              <button mat-stroked-button type="submit"><mat-icon>add</mat-icon>Add course</button>
            </form>
          </section>
        </mat-tab>

        <mat-tab label="SKILLS">
          <section class="tab-panel skills-grid">
            <ng-container *ngTemplateOutlet="skillList; context: { title: 'Tools and technologies', skills: collaborator().skills.toolsAndTechnologies }" />
            <ng-container *ngTemplateOutlet="skillList; context: { title: 'Languages', skills: collaborator().skills.languages }" />
            <ng-container *ngTemplateOutlet="skillList; context: { title: 'Functional', skills: collaborator().skills.functionals }" />
            <ng-container *ngTemplateOutlet="skillList; context: { title: 'Personal', skills: collaborator().skills.personal }" />
          </section>
        </mat-tab>

        <mat-tab label="PROFESSIONAL EXPERIENCE">
          <section class="tab-panel">
            @for (experience of collaborator().professionalExperience; track experience.id) {
              <article class="experience-item">
                <header>
                  <h2>{{ experience.company }}</h2>
                  <span>{{ experience.startDate }} - {{ experience.endDate }}</span>
                </header>
                @for (project of experience.projects; track project.id) {
                  <div class="project-block">
                    <h3>{{ project.project }}</h3>
                    <p>{{ project.client }} · {{ project.sector }} · {{ project.role }}</p>
                    <ul>
                      @for (responsibility of project.responsibilities; track responsibility) {
                        <li>{{ responsibility }}</li>
                      }
                    </ul>
                    <mat-chip-set>
                      @for (technology of project.technologies; track technology) {
                        <mat-chip>{{ technology }}</mat-chip>
                      }
                    </mat-chip-set>
                  </div>
                }
              </article>
            }

            <form [formGroup]="experienceForm" class="add-form experience-form" (ngSubmit)="addExperience()">
              <h2>Add experience</h2>
              <mat-form-field appearance="outline">
                <mat-label>Project</mat-label>
                <input matInput formControlName="project" />
              </mat-form-field>
              <mat-form-field appearance="outline">
                <mat-label>Client</mat-label>
                <input matInput formControlName="client" />
              </mat-form-field>
              <mat-form-field appearance="outline">
                <mat-label>Role</mat-label>
                <input matInput formControlName="role" />
              </mat-form-field>
              <button mat-stroked-button type="submit"><mat-icon>add</mat-icon>Add experience</button>
            </form>
          </section>
        </mat-tab>

        <mat-tab label="VIEW CV">
          <section class="tab-panel view-cv">
            <div class="view-actions">
              <button mat-flat-button color="primary" type="button" (click)="startImport()">
                <mat-icon>upload_file</mat-icon>
                Import CV
              </button>
            </div>

            @if (importing()) {
              <div class="import-state">
                <mat-spinner diameter="32" />
                <span>Extracting structured CV information...</span>
              </div>
            }

            @if (pendingImport()) {
              <mat-card appearance="outlined" class="review-card">
                <mat-card-header>
                  <mat-icon mat-card-avatar>fact_check</mat-icon>
                  <mat-card-title>Review extracted CV data</mat-card-title>
                  <mat-card-subtitle>Mock AI extraction ready to apply</mat-card-subtitle>
                </mat-card-header>
                <mat-card-content>
                  <p>Detected {{ pendingSkillCount() }} new skills, one AI Week certification, and one internal project experience.</p>
                </mat-card-content>
                <mat-card-actions>
                  <button mat-flat-button color="primary" type="button" (click)="confirmImport()">Apply to CV</button>
                  <button mat-button type="button" (click)="pendingImport.set(null)">Discard</button>
                </mat-card-actions>
              </mat-card>
            }

            <section class="cv-summary">
              <h2>{{ collaborator().displayName }}</h2>
              <p>{{ collaborator().jobTitle }} · {{ collaborator().agencyName }} · {{ collaborator().location }}</p>
              <p>{{ collaborator().biography }}</p>

              <mat-divider />

              <h3>Top skills</h3>
              <mat-chip-set>
                @for (skill of topSkills(); track skill.name) {
                  <mat-chip>{{ skill.name }}</mat-chip>
                }
              </mat-chip-set>

              <h3>Experience</h3>
              @for (experience of collaborator().professionalExperience; track experience.id) {
                <p><strong>{{ experience.company }}</strong> · {{ experience.startDate }} - {{ experience.endDate }}</p>
              }
            </section>
          </section>
        </mat-tab>
      </mat-tab-group>
    </mat-card>

    <ng-template #skillList let-title="title" let-skills="skills">
      <section class="skill-section">
        <h2>{{ title }}</h2>
        @for (skill of skills; track skill.name) {
          <div class="skill-row">
            <div>
              <span>{{ skill.name }}</span>
              <strong>{{ skill.level }}%</strong>
            </div>
            <mat-progress-bar mode="determinate" [value]="skill.level" />
          </div>
        }
      </section>
    </ng-template>
  `,
  styleUrl: './cv.component.scss',
})
export class CvComponent {
  private readonly data = inject(CollaboratorDataService);
  private readonly importer = inject(CvImportService);
  private readonly fb = inject(FormBuilder);

  protected readonly collaborator = computed(() => this.data.selectedCollaborator());
  protected readonly importing = signal(false);
  protected readonly pendingImport = signal<CvImportResult | null>(null);
  protected readonly topSkills = computed(() => this.collaborator().skills.toolsAndTechnologies.slice(0, 8));
  protected readonly pendingSkillCount = computed(
    () => this.pendingImport()?.skills?.toolsAndTechnologies.length ?? 0,
  );

  protected readonly educationForm = this.fb.nonNullable.group({
    name: ['', Validators.required],
    center: ['', Validators.required],
  });

  protected readonly experienceForm = this.fb.nonNullable.group({
    project: ['', Validators.required],
    client: ['', Validators.required],
    role: ['', Validators.required],
  });

  addCourse(): void {
    if (this.educationForm.invalid) {
      this.educationForm.markAllAsTouched();
      return;
    }

    const form = this.educationForm.getRawValue();
    this.data.addCourse({
      name: form.name,
      center: form.center,
      finishDate: '2026/06',
      hours: 40,
      typology: 'technical',
    });
    this.educationForm.reset();
  }

  addExperience(): void {
    if (this.experienceForm.invalid) {
      this.experienceForm.markAllAsTouched();
      return;
    }

    const form = this.experienceForm.getRawValue();
    this.data.addExperience({
      company: 'Sopra Steria',
      startDate: '2026/06',
      endDate: 'Present',
      projects: [
        {
          id: Date.now(),
          project: form.project,
          client: form.client,
          sector: 'Technology',
          role: form.role,
          responsibilities: ['Documented and delivered a POC experience.'],
          technologies: ['Angular', 'Angular Material'],
          startDate: '2026/06',
          endDate: 'Present',
        },
      ],
    });
    this.experienceForm.reset();
  }

  async startImport(): Promise<void> {
    this.importing.set(true);
    const result = await this.importer.extractFromDocument('linkedin-export.pdf', this.collaborator());
    this.pendingImport.set(result);
    this.importing.set(false);
  }

  confirmImport(): void {
    const result = this.pendingImport();

    if (!result) {
      return;
    }

    this.data.applyImport(result);
    this.pendingImport.set(null);
  }
}
