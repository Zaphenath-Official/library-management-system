"""python manage.py seed_data  -> safe to run many times (idempotent)."""
from django.core.management.base import BaseCommand

from library.models import Author, Book, Category, Member


class Command(BaseCommand):
    help = "Load demo data for the Kisii University Library API"

    def handle(self, *args, **options):
        cats = {n: Category.objects.get_or_create(name=n)[0]
                for n in ["Computer Science", "Mathematics", "Literature", "Business"]}
        authors = {n: Author.objects.get_or_create(name=n)[0]
                   for n in ["Thomas H. Cormen", "Ngugi wa Thiong'o", "Andrew S. Tanenbaum", "Chinua Achebe"]}

        books = [
            ("9780262046305", "Introduction to Algorithms", "Computer Science", "Thomas H. Cormen", 5),
            ("9780133591620", "Computer Networks", "Computer Science", "Andrew S. Tanenbaum", 3),
            ("9780435908454", "Weep Not, Child", "Literature", "Ngugi wa Thiong'o", 4),
            ("9780385474542", "Things Fall Apart", "Literature", "Chinua Achebe", 6),
        ]
        for isbn, title, cat, author, copies in books:
            book, created = Book.objects.get_or_create(
                isbn=isbn,
                defaults={"title": title, "category": cats[cat], "total_copies": copies, "available_copies": copies},
            )
            if created:
                book.authors.add(authors[author])

        members = [
            ("IN13/00024/24", "Daniel", "Munywoki", "daniel@example.com", Member.MemberType.STUDENT),
            ("IN13/00002/24", "Joseph", "Kung'u", "joseph@example.com", Member.MemberType.STUDENT),
            ("STAFF/0001", "Grace", "Ondieki", "grace@example.com", Member.MemberType.STAFF),
        ]
        for reg, first, last, email, mtype in members:
            Member.objects.get_or_create(
                reg_no=reg,
                defaults={"first_name": first, "last_name": last, "email": email, "member_type": mtype},
            )
        self.stdout.write(self.style.SUCCESS("Seed data loaded."))
