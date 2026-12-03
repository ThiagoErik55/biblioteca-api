import json
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from datetime import date
from .models import Book, Loan

def book_to_dict(book):
    return{
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "year": book.year,
        "available": book.available,
        "created_at": book.created_at.isoformat(),
    }

def parse_body(request):
    try:
        return json.loads(request.body)
    except json.JSONDecodeError:
        return None

@csrf_exempt
def book_list(request):
    if request.method == "GET":
        books = Book.objects.all()
        return JsonResponse([book_to_dict(b) for b in books], safe=False, status=200)
    
    if request.method == "POST":
        body = parse_body(request)
        if body is None:
            return JsonResponse({"error": "JSON inválido"}, status=400)

        for field in ["title", "author", "year"]:
            if field not in body:
                return JsonResponse({"error": f"Campo '{field}' obrigatório"}, status=400)

        book = Book.objects.create(
            title=body["title"],
            author=body["author"],
            year=body["year"],
            available=body.get("available", True),
        )
        return JsonResponse(book_to_dict(book), status=201)

    return JsonResponse({"error": "Método não permitido"}, status=405)

@csrf_exempt
def book_detail(request, id):
    try:
        book = Book.objects.get(id=id)
    except Book.DoesNotExist:
        return JsonResponse({"error": "Livro não encontrado"}, status=404)

    if request.method == "GET":
        return JsonResponse(book_to_dict(book), status=200)

    if request.method == "PUT":
        body = parse_body(request)
        if body is None:
            return JsonResponse({"error": "JSON inválido"}, status=400)

        for field in ["title", "author", "year"]:
            if field not in body:
                return JsonResponse({"error": f"Campo '{field}' obrigatório"}, status=400)

        book.title = body["title"]
        book.author = body["author"]
        book.year = body["year"]
        book.available = body.get("available", book.available)
        book.save()
        return JsonResponse(book_to_dict(book), status=200)

    if request.method == "DELETE":
        book.delete()
        return HttpResponse(status=204)

    return JsonResponse({"error": "Método não permitido"}, status=405)


def book_available(request):
    if request.method != "GET":
        return JsonResponse({"error": "Método não permitido"}, status=405)

    books = Book.objects.filter(available=True)
    return JsonResponse([book_to_dict(b) for b in books], safe=False, status=200)

def loan_to_dict(loan):
    return{
        "id": loan.id,
        "book_id": loan.book_id,
        "person_name": loan.person_name,
        "loan_date": loan.loan_date.isoformat(),
        "return_date": loan.return_date.isoformat() if loan.return_date else None,
    }

def parse_date(value):
    if value is None:
        return None
    try:
        return date.fromisoformat(value)
    except (ValueError, TypeError):
        raise ValueError

@csrf_exempt
def loan_list(request):
    if request.method == "GET":
        loans = Loan.objects.all()
        return JsonResponse([loan_to_dict(l) for l in loans], safe=False, status=200)

    if request.method == "POST":
        body = parse_body(request)
        if body is None:
            return JsonResponse({"error": "JSON inválido"}, status=400)

        for field in ["book_id", "person_name", "loan_date"]:
            if field not in body:
                return JsonResponse({"error": f"Campo '{field}' obrigatório"}, status=400)

        try:
            book = Book.objects.get(id=body["book_id"])
        except Book.DoesNotExist:
            return JsonResponse({"error": "Livro não encontrado"}, status=404)

        if not book.available:
            return JsonResponse({"error": "Livro indisponível"}, status=400)

        try:
            loan_date = parse_date(body["loan_date"])
            return_date = parse_date(body.get("return_date"))
        except ValueError:
            return JsonResponse({"error": "Data inválida. Use AAAA-MM-DD"}, status=400)

        loan = Loan.objects.create(
            book=book,
            person_name=body["person_name"],
            loan_date=loan_date,
            return_date=return_date,
        )

        if return_date is None:
            book.available = False
            book.save()

        return JsonResponse(loan_to_dict(loan), status=201)

    return JsonResponse({"error": "Método não permitido"}, status=405)


@csrf_exempt
def loan_detail(request, id):
    try:
        loan = Loan.objects.get(id=id)
    except Loan.DoesNotExist:
        return JsonResponse({"error": "Empréstimo não encontrado"}, status=404)

    if request.method == "GET":
        return JsonResponse(loan_to_dict(loan), status=200)

    if request.method == "PUT":
        body = parse_body(request)
        if body is None:
            return JsonResponse({"error": "JSON inválido"}, status=400)

        for field in ["book_id", "person_name", "loan_date"]:
            if field not in body:
                return JsonResponse({"error": f"Campo '{field}' obrigatório"}, status=400)

        try:
            loan_date = parse_date(body["loan_date"])
            return_date = parse_date(body.get("return_date"))
        except ValueError:
            return JsonResponse({"error": "Data inválida. Use AAAA-MM-DD"}, status=400)

        # Troca de livro
        if body["book_id"] != loan.book.id:
            try:
                new_book = Book.objects.get(id=body["book_id"])
            except Book.DoesNotExist:
                return JsonResponse({"error": "Livro não encontrado"}, status=404)

            if not new_book.available and return_date is None:
                return JsonResponse({"error": "Livro indisponível"}, status=400)

            # libera o livro antigo
            old_book = loan.book
            old_book.available = True
            old_book.save()

            loan.book = new_book

        loan.person_name = body["person_name"]
        loan.loan_date = loan_date
        loan.return_date = return_date
        loan.save()

        loan.book.available = return_date is not None
        loan.book.save()

        return JsonResponse(loan_to_dict(loan), status=200)

    if request.method == "DELETE":
        if loan.return_date is None:
            loan.book.available = True
            loan.book.save()
        loan.delete()
        return HttpResponse(status=204)

    return JsonResponse({"error": "Método não permitido"}, status=405)