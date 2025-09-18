from rest_framework import viewsets, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from .models import Author, Book, Member, Loan
from .serializers import AuthorSerializer, BookSerializer, MemberSerializer, LoanSerializer
from rest_framework.decorators import action
from django.utils import timezone
from .tasks import send_loan_notification

class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer

class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all().select_related("author")
    serializer_class = BookSerializer

    pagination_class = PageNumberPagination

    @action(detail=True, methods=['post'])
    def loan(self, request, pk=None):
        book = self.get_object()
        if book.available_copies < 1:
            return Response({'error': 'No available copies.'}, status=status.HTTP_400_BAD_REQUEST)
        member_id = request.data.get('member_id')
        try:
            member = Member.objects.get(id=member_id)
        except Member.DoesNotExist:
            return Response({'error': 'Member does not exist.'}, status=status.HTTP_400_BAD_REQUEST)
        loan = Loan.objects.create(book=book, member=member)
        book.available_copies -= 1
        book.save()
        noti = send_loan_notification.delay(loan.id)
        print("notification task:", noti)
        return Response({'status': 'Book loaned successfully.'}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def return_book(self, request, pk=None):
        book = self.get_object()
        member_id = request.data.get('member_id')
        try:
            loan = Loan.objects.get(book=book, member__id=member_id, is_returned=False)
        except Loan.DoesNotExist:
            return Response({'error': 'Active loan does not exist.'}, status=status.HTTP_400_BAD_REQUEST)
        loan.is_returned = True
        loan.return_date = timezone.now().date()
        loan.save()
        book.available_copies += 1
        book.save()
        return Response({'status': 'Book returned successfully.'}, status=status.HTTP_200_OK)

class MemberViewSet(viewsets.ModelViewSet):
    queryset = Member.objects.all()
    serializer_class = MemberSerializer

class LoanViewSet(viewsets.ModelViewSet):
    queryset = Loan.objects.all()
    serializer_class = LoanSerializer

    @action(detail=True, method=['post'])
    def extend_due_loan(self, request, pk=None):
        try: 
            loan=self.get_object()
        except Loan.DoesNotExist:
            return Response({"error": "Loan does not exist"}, status=status.HTTP_400_BAD_REQUEST)
        
        if loan.is_returned or loan.due_date < date.today():
            return Response({"error": "this laon is alrady due dated"}, status=status.HTTP_400_BAD_REQUEST)
        
        additional_days = request.data.get("additional_days")

        if not isinstance(addtional_days, int) or additional_days <= 0:
            return Response({"error": "additional_days field is required"}, status=status.HTTP_400_BAD_REQUEST)
        with transaction.atomic():
            new_due_date = loan.due_date + timedelta(days=additional_days)
            loan.due_date = new_due_date
            loan.save()


        serilizer = self.get_serializer(loan)
        return Response(serilizer.data, status=status.HTTP_200_OK)
    