import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router'; // Required for routerLink [cite: 105]
import { AuthService } from '@auth0/auth0-angular'; // Required for authentication [cite: 91]

@Component({
  selector: 'app-navigation',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './nav.component.html',
  styles: []
})
export class NavComponent {
  // Inject services using the modern pattern [cite: 105]
  public authService = inject(AuthService);
  private router = inject(Router);

  // Function to ensure user returns to the same page after login [cite: 102, 110]
  login() {
    this.authService.loginWithRedirect({
      appState: { target: this.router.url }
    });
  }

  logout() {
    this.authService.logout({
      logoutParams: { returnTo: window.location.origin }
    });
  }
}
