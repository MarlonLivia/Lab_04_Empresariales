from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import LibraryUser, ReadingList, BookReview

@admin.register(LibraryUser)
class LibraryUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Library Extra', {'fields': ('bio', 'favorite_categories', 'profile_image')}),
    )
    filter_horizontal = ('groups', 'user_permissions', 'favorite_categories')

@admin.register(ReadingList)
class ReadingListAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'is_public', 'created_at')
    search_fields = ('name', 'user__username')
    list_filter = ('is_public',)

@admin.register(BookReview)
class BookReviewAdmin(admin.ModelAdmin):
    list_display = ('book', 'user', 'rating', 'created_at')
    search_fields = ('book__title', 'user__username')
    list_filter = ('rating',)
