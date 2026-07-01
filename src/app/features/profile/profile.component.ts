import { Component, effect, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { CollaboratorDataService } from '../../core/services/collaborator-data.service';

@Component({
  selector: 'app-profile',
  imports: [ReactiveFormsModule, MatButtonModule, MatCardModule, MatFormFieldModule, MatIconModule, MatInputModule],
  template: `
    <mat-card appearance="outlined" class="profile-card">
      <mat-card-header>
        <mat-icon mat-card-avatar>badge</mat-icon>
        <mat-card-title>My Profile</mat-card-title>
        <mat-card-subtitle>Core collaborator information</mat-card-subtitle>
      </mat-card-header>

      <mat-card-content>
        <form [formGroup]="form" class="profile-form" (ngSubmit)="save()">
          <mat-form-field appearance="outline">
            <mat-label>Name</mat-label>
            <input matInput formControlName="name" />
          </mat-form-field>

          <mat-form-field appearance="outline">
            <mat-label>Job title</mat-label>
            <input matInput formControlName="jobTitle" />
          </mat-form-field>

          <mat-form-field appearance="outline">
            <mat-label>GitHub account</mat-label>
            <input matInput formControlName="gitHub" />
          </mat-form-field>

          <mat-form-field appearance="outline">
            <mat-label>LinkedIn account</mat-label>
            <input matInput formControlName="linkedIn" />
          </mat-form-field>

          <mat-form-field appearance="outline" class="bio-field">
            <mat-label>Short biography</mat-label>
            <textarea matInput rows="5" formControlName="biography"></textarea>
          </mat-form-field>

          <button mat-flat-button color="primary" type="submit">
            <mat-icon>save</mat-icon>
            Save profile
          </button>
        </form>
      </mat-card-content>
    </mat-card>
  `,
  styleUrl: './profile.component.scss',
})
export class ProfileComponent {
  private readonly data = inject(CollaboratorDataService);
  private readonly fb = inject(FormBuilder);

  protected readonly form = this.fb.nonNullable.group({
    name: ['', Validators.required],
    jobTitle: ['', Validators.required],
    gitHub: ['', Validators.required],
    linkedIn: ['', Validators.required],
    biography: ['', Validators.required],
  });

  constructor() {
    effect(() => {
      const collaborator = this.data.selectedCollaborator();
      this.form.patchValue({
        name: collaborator.displayName,
        jobTitle: collaborator.jobTitle,
        gitHub: collaborator.gitHub,
        linkedIn: collaborator.linkedIn,
        biography: collaborator.biography,
      });
    });
  }

  save(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    this.data.updateProfile(this.form.getRawValue());
  }
}
