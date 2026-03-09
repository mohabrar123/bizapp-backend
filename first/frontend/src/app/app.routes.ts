import { Routes } from '@angular/router';
import { HomeComponent } from './home.component';
import { Businesses } from './components/businesses/businesses';

export const routes: Routes = [
  {
    path: '',
    component: HomeComponent,
    title: 'Home | Consultancy Portal'
  },
  {
    path: 'businesses',
    component: Businesses,
    title: 'Business Directory'
  },
  {
    path: '**',
    redirectTo: '',
    pathMatch: 'full'
  }
];
