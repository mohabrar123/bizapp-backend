import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core'; // 1. Added 'inject' here
import { AuthService } from '@auth0/auth0-angular';

@Injectable({
  providedIn: 'root'
})
export class WebService {
  // 2. Use the inject function for both services
  private http = inject(HttpClient);
  public authService = inject(AuthService);

  getBusinesses() {
    return this.http.get('http://localhost:5000/api/v1.0/businesses');
  }
// NEW: Method to post a review to your Flask API
  postReview(businessId: any, review: any) {
    let postData = new FormData();
    postData.append("username", review.username);
    postData.append("comment", review.comment);
    postData.append("stars", review.stars);

    return this.http.post(
      `http://localhost:5000/api/v1.0/businesses/${businessId}/reviews`,
      postData
    );
  }

}
