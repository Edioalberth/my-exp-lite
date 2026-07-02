import { TestBed } from '@angular/core/testing';
import { AuthService } from './auth.service';
import { CollaboratorDataService } from './collaborator-data.service';

describe('AuthService', () => {
  let auth: AuthService;
  let collaboratorData: CollaboratorDataService;

  beforeEach(() => {
    TestBed.configureTestingModule({});
    auth = TestBed.inject(AuthService);
    collaboratorData = TestBed.inject(CollaboratorDataService);
  });

  it('rejects a non-Sopra email even when the password is strong', () => {
    expect(auth.login('maria.lopez@example.com', 'Maria@20501')).toBe(false);
    expect(auth.isAuthenticated()).toBe(false);
  });

  it('rejects an unknown Sopra email', () => {
    expect(auth.login('unknown@soprasteria.com', 'Unknown@20599')).toBe(false);
    expect(auth.isAuthenticated()).toBe(false);
  });

  it('rejects a known email with the wrong password', () => {
    expect(auth.login('maria.lopez@soprasteria.com', 'Wrong@20501')).toBe(false);
    expect(auth.isAuthenticated()).toBe(false);
  });

  it('authenticates a known collaborator and selects that collaborator data', () => {
    expect(auth.login('carlos.garcia@soprasteria.com', 'Carlos@20502')).toBe(true);

    expect(auth.isAuthenticated()).toBe(true);
    expect(auth.email()).toBe('carlos.garcia@soprasteria.com');
    expect(collaboratorData.selectedCollaborator().id).toBe(20502);
    expect(collaboratorData.selectedCollaborator().displayName).toContain('Carlos');
  });

  it('normalizes email whitespace and casing before matching', () => {
    expect(auth.login('  LAURA.SANCHEZ@SOPRASTERIA.COM  ', 'Laura@20503')).toBe(true);

    expect(auth.email()).toBe('laura.sanchez@soprasteria.com');
    expect(collaboratorData.selectedCollaborator().id).toBe(20503);
  });

  it('authenticates the sparse CV onboarding collaborator', () => {
    expect(auth.login('edioalberth.garcia@soprasteria.com', 'Edioalberth@20511')).toBe(true);

    expect(auth.email()).toBe('edioalberth.garcia@soprasteria.com');
    expect(collaboratorData.selectedCollaborator().id).toBe(20511);
    expect(collaboratorData.selectedCollaborator().education.studies).toEqual([]);
  });

  it('normalizes pasted password whitespace before matching demo credentials', () => {
    expect(auth.login('edioalberth.garcia@soprasteria.com', '  Edioalberth@20511  ')).toBe(true);

    expect(collaboratorData.selectedCollaborator().id).toBe(20511);
  });
});
