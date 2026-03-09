// import { ApplicationConfig } from '@angular/core';
// import { provideRouter } from '@angular/router';
// import { provideHttpClient } from '@angular/common/http';
// import { routes } from './app.routes';
//
// export const appConfig: ApplicationConfig = {
//   providers: [
//     provideRouter(routes),
//     provideHttpClient() // Replaces HttpClientModule
//   ]
// };
import { ApplicationConfig } from '@angular/core';
import { provideRouter } from '@angular/router';
import { provideHttpClient } from '@angular/common/http';
import { provideAuth0 } from '@auth0/auth0-angular'; // Import this
import { routes } from './app.routes';

export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(routes),
    provideHttpClient(),
    // Modern way to configure Auth0
    provideAuth0({
      domain: 'mohabrar43.uk.auth0.com',
      clientId: '1bGzPzRSnprdJj4UiBZHv8Ewj38BosPi',
      authorizationParams: {
        redirect_uri: window.location.origin
      }
    }),
  ]
};
