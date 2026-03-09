import { Component, inject } from '@angular/core'; // 1. Added 'inject' here
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { AuthService } from '@auth0/auth0-angular';

@Component({
  selector: 'app-home',
  standalone: true,
  // 2. Added RouterModule so <router-outlet> or [routerLink] works
  imports: [CommonModule, RouterModule],
  templateUrl: './home.component.html',
  styleUrl: './home.component.css'
})
export class HomeComponent {
  // 3. We name this 'authService' to match your HTML's expectations
  public authService = inject(AuthService);

  login() {
    this.authService.loginWithRedirect();
  }

  logout() {
    this.authService.logout({
      logoutParams: { returnTo: window.location.origin }
    });
  }
}
