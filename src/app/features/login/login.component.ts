import { Component, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { AuthService, SAFE_PASSWORD_PATTERN } from '../../core/services/auth.service';

@Component({
  selector: 'app-login',
  imports: [ReactiveFormsModule, MatButtonModule, MatCardModule, MatFormFieldModule, MatIconModule, MatInputModule],
  template: `
    <main class="login-page">
      <section class="login-panel">
        <div class="brand-block">
          <span class="brand-mark">mE</span>
          <div>
            <h1>myExpLite</h1>
            <p>Collaborator CV management</p>
          </div>
        </div>

        <mat-card appearance="outlined">
          <mat-card-header>
            <mat-card-title>Sign in</mat-card-title>
            <mat-card-subtitle>Use your Sopra Steria account</mat-card-subtitle>
          </mat-card-header>

          <mat-card-content>
            <form [formGroup]="form" (ngSubmit)="submit()">
              <mat-form-field appearance="outline">
                <mat-label>Email</mat-label>
                <input matInput formControlName="email" autocomplete="email" />
                <mat-icon matSuffix>alternate_email</mat-icon>
                @if (form.controls.email.hasError('email') || form.controls.email.hasError('required')) {
                  <mat-error>Enter a valid email address</mat-error>
                } @else if (form.controls.email.hasError('sopraDomain')) {
                  <mat-error>Email must use @soprasteria.com</mat-error>
                }
              </mat-form-field>

              <mat-form-field appearance="outline">
                <mat-label>Password</mat-label>
                <input matInput type="password" formControlName="password" autocomplete="current-password" />
                <mat-icon matSuffix>lock</mat-icon>
                @if (form.controls.password.invalid) {
                  <mat-error>Use 8+ chars with upper, lower, number, and symbol</mat-error>
                }
              </mat-form-field>

              @if (loginFailed) {
                <p class="error-message">Email or password does not match a demo collaborator.</p>
              }

              <button mat-flat-button color="primary" type="submit">Login</button>
            </form>
          </mat-card-content>
        </mat-card>
      </section>
    </main>
  `,
  styleUrl: './login.component.scss',
})
export class LoginComponent {
  private readonly auth = inject(AuthService);
  private readonly fb = inject(FormBuilder);
  private readonly router = inject(Router);

  protected loginFailed = false;
  protected readonly form = this.fb.nonNullable.group({
    email: ['', [Validators.required, Validators.email, sopraDomainValidator]],
    password: ['', [Validators.required, Validators.pattern(SAFE_PASSWORD_PATTERN)]],
  });

  submit(): void {
    this.loginFailed = false;

    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    const { email, password } = this.form.getRawValue();

    if (this.auth.login(email, password)) {
      void this.router.navigateByUrl('/');
      return;
    }

    this.loginFailed = true;
  }
}

function sopraDomainValidator(control: { value: string }) {
  return control.value.toLowerCase().endsWith('@soprasteria.com') ? null : { sopraDomain: true };
}
