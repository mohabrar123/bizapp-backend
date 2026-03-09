import { Component, signal } from '@angular/core';
import { RouterOutlet, RouterLink } from '@angular/router';
import { CommonModule } from '@angular/common';
import { NavComponent } from './nav.component'; // Import the new component

@Component({
  selector: 'app-root',
  standalone: true,
  // Combined all necessary imports into one array
  imports: [
    RouterOutlet,
    RouterLink,
    CommonModule,
    NavComponent
  ],
  // Use templateUrl to point to your app.html file
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App {
  protected readonly title = signal('D1');
  title1 = "Muhammad Abrar";
}
