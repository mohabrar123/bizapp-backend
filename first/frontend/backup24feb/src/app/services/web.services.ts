import { HttpClient } from '@angular/common/http';
export class WebService {
constructor(private http: HttpClient) {}
getBusinesses() {
  return this.http.get(
'http://localhost:5000/api/v1.0/businesses')
.subscribe((response: any) => {
this.business_list = response;
console.log(response)
})
}}

