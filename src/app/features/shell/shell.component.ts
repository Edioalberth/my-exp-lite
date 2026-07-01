import { Component, computed, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatToolbarModule } from '@angular/material/toolbar';
import { MatTabsModule } from '@angular/material/tabs';
import { AuthService } from '../../core/services/auth.service';
import { CollaboratorDataService } from '../../core/services/collaborator-data.service';
import { CvComponent } from '../cv/cv.component';
import { ProfileComponent } from '../profile/profile.component';

@Component({
  selector: 'app-shell',
  imports: [MatButtonModule, MatIconModule, MatTabsModule, MatToolbarModule, CvComponent, ProfileComponent],
  template: `
    <mat-toolbar class="app-toolbar">
      <div class="brand">myExpLite</div>
      <nav class="top-nav" aria-label="Main navigation">
        <button mat-button [class.active]="section() === 'profile'" (click)="section.set('profile')">My Profile</button>
        <button mat-button [class.active]="section() === 'cv'" (click)="section.set('cv')">My CV</button>
      </nav>
      <span class="spacer"></span>
      <span class="user-label">{{ auth.email() }}</span>
      <button mat-icon-button aria-label="Logout" (click)="logout()">
        <mat-icon>logout</mat-icon>
      </button>
    </mat-toolbar>

    <main class="app-main">
      <header class="page-header">
        <div>
          <p class="eyebrow">Sopra Steria Spain · AI Week Training</p>
          <h1>{{ collaborator().displayName }}</h1>
          <p>{{ collaborator().jobTitle }} · {{ collaborator().divisionName }}</p>
        </div>
        <div class="completion-pill">{{ collaborator().completion }}% CV completed</div>
      </header>

      @if (section() === 'profile') {
        <app-profile />
      } @else {
        <app-cv />
      }
    </main>
  `,
  styleUrl: './shell.component.scss',
})
export class ShellComponent {
  protected readonly auth = inject(AuthService);
  private readonly data = inject(CollaboratorDataService);
  private readonly router = inject(Router);

  protected readonly section = signal<'profile' | 'cv'>('profile');
  protected readonly collaborator = computed(() => this.data.selectedCollaborator());

  logout(): void {
    this.auth.logout();
    void this.router.navigateByUrl('/login');
  }
}
