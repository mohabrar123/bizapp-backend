import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { WebService } from '../../services/web.services';
import { ReactiveFormsModule, FormBuilder, Validators } from '@angular/forms';

@Component({
  selector: 'app-businesses',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  templateUrl: './businesses.html',
  styleUrl: './businesses.css'
  // FIX: logoPath was removed from here. Component metadata only takes specific Angular properties.
})
export class Businesses implements OnInit {
  // 1. Property Declarations
  business_list: any = [];
  reviewForm: any;

  // FIX: Corrected syntax. No 'this' prefix during declaration, and use 'string' (lowercase).
  // Also, in Angular, paths should usually start from 'assets/' directly.
  logoPath: string = 'uulogo.svg';

  // 2. Service Injections (Modern Pattern)
  private fb = inject(FormBuilder);
  public webService = inject(WebService);

  ngOnInit() {
    // 3. Initialize the Review Form first
    this.reviewForm = this.fb.group({
      username: ['', Validators.required],
      comment: ['', Validators.required],
      stars: [5, [Validators.min(1), Validators.max(5)]]
    });

    // 4. Fetch the data with error handling
    this.fetchData();
  }

  fetchData() {
    this.webService.getBusinesses().subscribe({
      next: (response: any) => {
        this.business_list = response;
        console.log("Data loaded successfully");
      },
      error: (err: any) => {
        console.error("Flask API Error:", err);
      }
    });
  }

  // 5. Submit Logic
  onSubmit(businessId: any) {
    if (this.reviewForm.valid) {
      this.webService.postReview(businessId, this.reviewForm.value).subscribe({
        next: (response: any) => {
          this.reviewForm.reset({ stars: 5 });
          alert("Review posted successfully!");
          this.fetchData(); // Refresh the list to show the new review
        },
        error: (err: any) => {
          console.error("Error posting review:", err);
        }
      });
    }
  }
}
