from django.contrib import admin

from .models import Author, Book, Category, Fine, Loan, Member, Notification, Payment, Reservation

for model in (Author, Category, Book, Member, Loan, Reservation, Fine, Payment, Notification):
    admin.site.register(model)
