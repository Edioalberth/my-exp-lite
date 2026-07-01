import { Routes } from '@angular/router';
import { authGuard } from './core/guards/auth.guard';
import { LoginComponent } from './features/login/login.component';
import { ShellComponent } from './features/shell/shell.component';

export const routes: Routes = [
	{ path: 'login', component: LoginComponent },
	{ path: '', component: ShellComponent, canActivate: [authGuard] },
	{ path: '**', redirectTo: '' },
];
