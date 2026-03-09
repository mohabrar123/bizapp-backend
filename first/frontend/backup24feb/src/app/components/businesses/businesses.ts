import { Component } from '@angular/core';
import{WebService} from '../../services/web.services'

@Component({
  selector: 'app-businesses',
  imports: [],
  templateUrl: './businesses.html',
  styleUrl: './businesses.css',
})
export class Businesses {
  constructor(private webService: WebService)
business_list = [
{ name: "Pizza Place",
city: "Coleraine",
review_count: 10 },
{ name: "Wine Lake",
city: "Ballymoney",
review_count: 7 },
{ name: "Beer Tavern",
city: "Ballymena",
review_count: 12 }
]
    this.webService.getBusinesses()
}
