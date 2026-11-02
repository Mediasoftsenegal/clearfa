# Register your models here.
from django.contrib import admin
from django import forms
from django.db import models
from .models import Auteur,Categorie,Actualite,Commentaire,Documents,Photo,Annonces_recrutements,Formation,TypeFormation,Album
from django.utils.html import format_html
from tinymce.widgets import TinyMCE


# Register your models here.  
class auteurAdmin(admin.ModelAdmin):  
    list_display = ('nom','profil')
    search_fields = ('nom','profil')
    ordering = ('nom',)
     
admin.site.register(Auteur, auteurAdmin)

class PhotoInline(admin.TabularInline):
    model = Photo
    extra = 1
    fields = ['titre', 'image', 'ordre', 'description']

@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ['titre', 'categorie', 'nombre_photos', 'date_creation', 'est_publique']
    list_filter = ['categorie', 'est_publique', 'date_creation']
    search_fields = ['titre', 'description']
    inlines = [PhotoInline]

@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ['titre', 'album', 'date_upload', 'ordre']
    list_filter = ['album', 'date_upload']
    search_fields = ['titre', 'description']
    ordering = ['album', 'ordre']

@admin.register(Actualite)
class ActualiteAdmin(admin.ModelAdmin):
    formfield_overrides = {
        models.TextField: {'widget': TinyMCE(
            attrs={'cols': 80, 'rows': 30},
            mce_attrs={
                'height': 500,
                'width': '100%',
                'plugins': 'link image preview codesample table code lists fullscreen',
                'toolbar': 'undo redo | formatselect | bold italic | alignleft aligncenter alignright alignjustify | bullist numlist outdent indent | link image | code',
                'image_advtab': True,
                'file_browser_callback': 'djangoFileBrowser',
                'language': 'fr_FR'
            }
        )},
    }
    list_display = ('titre', 'get_categorie_nom', 'auteur', 'date_publication')
    
    def get_categorie_nom(self, obj):
        return obj.categorie.nom
    get_categorie_nom.short_description = 'Catégorie'
    get_categorie_nom.admin_order_field = 'categorie__nom'  # Permet le tri

    class Media:
        js = [
            '/static/tinymce/tinymce.min.js',
            '/static/js/tinymce_init.js',  # Créez ce fichier
        ]

@admin.register(Categorie)
class CategoriesAdmin(admin.ModelAdmin):
    list_display = ('nom', 'description_short')
    
    def description_short(self, obj):
        return obj.description[:50] + '...' if obj.description else ''
    description_short.short_description = 'Description'



class CommentaireInline(admin.TabularInline): 
    model = Commentaire
    extra = 0 
    
class ArticleAdmin (admin.ModelAdmin): 
    inlines = [CommentaireInline]

@admin.register(Documents)
class DocumentsAdmin(admin.ModelAdmin):
    list_display =('titredoc', 'categoriedoc', 'date_upload', 'est_public', 'lien_telechargement')
    list_filter = ('categoriedoc', 'est_public')
    search_fields = ('titre',)
    date_hierarchy = 'date_upload'

    def lien_telechargement(self,obj):
        if obj.fichier:
            return format_html('<a href="{}">Télécharger</a>',obj.fichier.url)
        return "-"
    lien_telechargement.short_description = 'Lien'

@admin.register(Annonces_recrutements)
class Annonces_recrutementsAdmin(admin.ModelAdmin):
    list_display =('titreannonce', 'categorieannonce', 'date_upload_ann', 'est_public', 'lien_telechargement')
    list_filter = ('categorieannonce', 'est_public')
    search_fields = ('titreannonce',)
    date_hierarchy = 'date_upload_ann'

    def lien_telechargement(self,obj):
        if obj.fichierannonce:
            return format_html('<a href="{}">Télécharger</a>',obj.fichierannonce.url)
        return "-"
    lien_telechargement.short_description = 'Lien'    

@admin.register(Formation)
class FormationAdmin(admin.ModelAdmin):
    formfield_overrides = {
        models.TextField: {'widget': TinyMCE(
            attrs={'cols': 80, 'rows': 30},
            mce_attrs={
                'height': 500,
                'width': '100%',
                'plugins': 'link image preview codesample table code lists fullscreen',
                'toolbar': 'undo redo | formatselect | bold italic | alignleft aligncenter alignright alignjustify | bullist numlist outdent indent | link image | code',
                'image_advtab': True,
                'file_browser_callback': 'djangoFileBrowser',
                'language': 'fr_FR'
            }
        )},
    }
    list_display = ('nom_formation', 'type', 'statut', 'date_mise_a_jour', 'est_publie','categorie_formation','img_miniature','img_formation')
    list_filter = ('statut', 'date_mise_a_jour','categorie_formation')
    search_fields = ('nom_formation', 'description')
    prepopulated_fields = {'slug': ('nom_formation',)}
    date_hierarchy = 'date_mise_a_jour'
    ordering = ('-date_mise_a_jour',)
    actions = ['publier_formations', 'depublier_formations']

    class Media:
        js = [
            '/static/tinymce/tinymce.min.js',
            '/static/js/tinymce_init.js',  # Créez ce fichier
        ]

@admin.register(TypeFormation)
class TypeFormation(admin.ModelAdmin):
    list_display = ('type',)
    list_filter = ('type',)
    search_fields = ('type',)   

