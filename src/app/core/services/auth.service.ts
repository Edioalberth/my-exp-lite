import { computed, inject, Injectable, signal } from '@angular/core';
import { CollaboratorDataService } from './collaborator-data.service';

export const SAFE_PASSWORD_PATTERN = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}$/;

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly collaboratorData = inject(CollaboratorDataService);
  private readonly userEmail = signal<string | null>(null);

  readonly email = this.userEmail.asReadonly();
  readonly isAuthenticated = computed(() => this.userEmail() !== null);

  login(email: string, password: string): boolean {
    const normalizedEmail = email.trim().toLowerCase();
    const normalizedPassword = password.trim();

    if (!normalizedEmail.endsWith('@soprasteria.com') || !SAFE_PASSWORD_PATTERN.test(normalizedPassword)) {
      return false;
    }

    const collaborator = this.collaboratorData.selectByCredentials(normalizedEmail, normalizedPassword);

    if (!collaborator) {
      return false;
    }

    this.userEmail.set(normalizedEmail);
    return true;
  }

  logout(): void {
    this.userEmail.set(null);
  }
}
