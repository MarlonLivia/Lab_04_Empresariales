from django.shortcuts import render, get_object_or_404
from django.db.models import Count
from .models import Author, Book, Category, Publisher

def home(request):
    """View for home page with library statistics"""
    context = {
        'total_books': Book.objects.count(),
        'total_authors': Author.objects.count(),
        'total_categories': Category.objects.count(),
        'total_publishers': Publisher.objects.count(),
        'categories': Category.objects.annotate(
            book_count=Count('books')
        ).order_by('-book_count')[:5],
        'recent_books': Book.objects.select_related('author').order_by('-publication_date')[:5],
    }
    return render(request, 'library/home.html', context)

def author_list(request):
    qs = Author.objects.all().order_by('name')
    paginator = Paginator(qs, 12)
    page = request.GET.get('page')
    authors = paginator.get_page(page)
    return render(request, 'library/author_list.html', {'authors': authors})

def author_detail(request, pk):
    author = get_object_or_404(Author, pk=pk)
    books = author.books.all()
    return render(request, 'library/author_detail.html', {'author': author, 'books': books})

def book_list(request):
    qs = Book.objects.select_related('author').order_by('title')
    paginator = Paginator(qs, 12)
    page = request.GET.get('page')
    books = paginator.get_page(page)
    return render(request, 'library/book_list.html', {'books': books})

def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    categories = book.categories.all()
    publications = book.publication_set.select_related('publisher').all()
    context = {'book': book, 'categories': categories, 'publications': publications}
    return render(request, 'library/book_detail.html', context)

def category_list(request):
    qs = Category.objects.annotate(book_count=Count('books')).order_by('name')
    paginator = Paginator(qs, 12)
    page = request.GET.get('page')
    categories = paginator.get_page(page)
    return render(request, 'library/category_list.html', {'categories': categories})

def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)
    books = category.books.all().select_related('author')
    return render(request, 'library/category_detail.html', {'category': category, 'books': books})

from django.core.paginator import Paginator  # <-- añade si no lo tienes

def publisher_list(request):
    """Lista de editoriales con paginación y conteo de libros"""
    publishers_qs = Publisher.objects.all().order_by('name')
    paginator = Paginator(publishers_qs, 12)  # 12 por página
    page_number = request.GET.get('page')
    publishers = paginator.get_page(page_number)
    return render(request, 'library/publisher_list.html', {'publishers': publishers})

def publisher_detail(request, pk):
    """Detalle de editorial con sus publicaciones/libros"""
    publisher = get_object_or_404(Publisher, pk=pk)
    # Libros publicados por esta editorial (a través de Publication)
    publications = (publisher.publication_set
                    .select_related('book')
                    .order_by('-date_published'))
    paginator = Paginator(publications, 10)
    page_number = request.GET.get('page')
    publications_page = paginator.get_page(page_number)
    context = {
        'publisher': publisher,
        'publications': publications_page,
    }
    return render(request, 'library/publisher_detail.html', context)

from django.db.models import Q  # añade si no lo tienes

def search(request):
    """Búsqueda global por libros, autores, categorías y editoriales"""
    query = request.GET.get('q', '').strip()
    books = authors = categories = publishers = []
    if query:
        books = Book.objects.select_related('author').filter(
            Q(title__icontains=query) | Q(isbn__icontains=query) | Q(author__name__icontains=query)
        ).order_by('title')[:25]

        authors = Author.objects.filter(
            name__icontains=query
        ).order_by('name')[:25]

        categories = Category.objects.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        ).order_by('name')[:25]

        publishers = Publisher.objects.filter(
            Q(name__icontains=query) | Q(email__icontains=query)
        ).order_by('name')[:25]

    context = {
        'q': query,
        'books': books,
        'authors': authors,
        'categories': categories,
        'publishers': publishers
    }
    return render(request, 'library/search_results.html', context)
