from celery import shared_task
from .models import Loan
from django.core.mail import send_mail
from django.conf import settings
from datetime import date

@shared_task
def send_loan_notification(loan_id):
    try:
        loan = Loan.objects.get(id=loan_id)
        member_email = loan.member.user.email
        book_title = loan.book.title
        sent = send_mail(
            subject='Book Loaned Successfully',
            message=f'Hello {loan.member.user.username},\n\nYou have successfully loaned "{book_title}".\nPlease return it by the due date.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[member_email],
            fail_silently=False,
        )
        print("send mail status:", sent)
        print("email sent to:", member_email)
    except Loan.DoesNotExist:
        pass

@shared_task
def check_overdue_loans():
    overdue_load  = Loan.objects.filter(is_returned=False, due_date__lt=date.today())
    member_overdue_books = {}
    for loan in overdue_load:
        member_email = loan.member.user.email
        if member_email not in member_overdue_books:
            member_overdue_books[member_email] = []

        member_overdue_books[member_email].append(loan.book.title)

    for email, books in member_overdue_books.items():
        message=f'Hello member,\n\nthis is the friendly reminder that you have the following book:  .\nPlease return it',
            
        for book_title in books:
            message += f"- {book_title} \n" 

        sent = send_mail(
            subject='overdue book reminder',
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
    print("over due email has been sent", sent)