from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.urls import reverse
from django.utils.timezone import now
from tinymce.models import HTMLField
from django.core.validators import FileExtensionValidator
from django.core.exceptions import ValidationError
from PIL import Image
from django.utils.text import slugify

import os
# Create your models here.

def upload_to(instance, filename):
    """Fonction pour organiser les uploads par date"""
    return f"actualites/{instance.date_publication.year}/{instance.date_publication.month}/{filename}"


class Auteur(models.Model):
    nom = models.CharField(max_length=155)
    photo = models.ImageField(upload_to='images/auteurs/')
    profil = models.CharField(max_length=255)
    
    def __str__(self):
       return f"{self.nom} {self.nom}"
    
class Categorie(models.Model):  # Convention: nom de classe en CamelCase
    nom = models.CharField("Nom de la catégorie", max_length=100)  # Nom plus générique
    description = models.TextField("Description", blank=True)
    tags = models.CharField(
        "Tags associés", 
        max_length=200,
        help_text="Séparez les tags par des virgules. Ex: Actualités,News",
        blank=True
    )

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ['nom']

    def __str__(self):
        return self.nom

    def get_tags_list(self):
        """Retourne les tags sous forme de liste"""
        return [tag.strip() for tag in self.tags.split(',')] if self.tags else []



def upload_to(instance, filename):
    """Génère le chemin d'upload pour les images"""
    base, ext = os.path.splitext(filename)
    return f"actualites/{instance.date_publication.year}/{instance.date_publication.month}/{base}{ext}"

def validate_slider_dimensions(image):
    """Valide les dimensions de l'image slider"""
    with Image.open(image) as img:
        if img.size != (1366, 568):
            raise ValidationError(
                f"L'image slider doit faire exactement 1366x568 pixels. Dimensions actuelles: {img.size[0]}x{img.size[1]}px"
            )

class Actualite(models.Model):
    titre = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    contenu = HTMLField()
    auteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='actualites')
    date_publication = models.DateTimeField(auto_now_add=False)
    date_mise_a_jour = models.DateTimeField(auto_now=True)
    categorie = models.ForeignKey(  # Nom plus clair que 'nomcategorie'
        Categorie, 
        on_delete=models.CASCADE,
        related_name='actualites',
        verbose_name="Catégorie"
    )
    # Image principale
    image = models.ImageField(
        upload_to=upload_to,
        verbose_name="Image à la une",
        help_text="Formats supportés: JPG, PNG"
    )
       
    # Nouveau champ image_slider
    image_slider = models.ImageField(
        upload_to='sliders/',
        verbose_name="Image pour slider",
        help_text="Format: JPG/PNG - Dimensions requises: 1366x568px",
        validators=[
            FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png']),
            validate_slider_dimensions
        ],
        blank=True,
        null=True
    )

    est_publie = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Actualité"
        verbose_name_plural = "Actualités"
        ordering = ['-date_publication']
        permissions = [
            ('publier_actualite', 'Peut publier une actualité'),
        ]

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.titre)
        
        super().save(*args, **kwargs)

        # Redimensionnement automatique de l'image slider si elle existe
        if self.image_slider:
            with Image.open(self.image_slider.path) as img:
                if img.size != (1366, 568):
                    output_size = (1366, 568)
                    img = img.resize(output_size, Image.Resampling.LANCZOS)
                    img.save(self.image_slider.path, quality=95)

    def get_absolute_url(self):
        return reverse('articles', kwargs={'slug': self.slug})

    @property
    def image_url(self):
        """Retourne l'URL de l'image ou None si non définie"""
        return self.image.url if self.image else None
    
    @property
    def slider_url(self):
        """Retourne l'URL de l'image slider"""
        return self.image_slider.url if self.image_slider else None

class Commentaire(models.Model):
    articles = models.ForeignKey(Actualite, on_delete=models.CASCADE)

def rename_long_filename(instance, filename):
    """
    Fonction d'upload personnalisée avec limite étendue à 500 caractères
    """
    # Séparation du nom et de l'extension
    filename, ext = os.path.splitext(filename)
    
    # Slugify et limitation à 495 caractères (500 - extension)
    filename = slugify(filename)[:495]
    
    # Organisation par date et retour du chemin complet
    upload_path = f"documents/{filename}{ext.lower()}"
    return upload_path

class Documents(models.Model):
    CATEGORIES = [
        ('rapports', 'Rapports'),
        ('newsletters', 'Newsletters'),
        ('publications', 'Autres publications'),
        ('pressbook', 'Pressbook'),
    ]
    
    titredoc = models.CharField(max_length=200, verbose_name="Titre du document")
    fichier = models.FileField(
        upload_to=rename_long_filename,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx','jpg']
            )
        ],
        verbose_name="Fichier",
        max_length=500  # Augmentation de la limite à 500 caractères
    )
    date_upload = models.DateField(auto_now_add=True, verbose_name="Date d'upload")
    categoriedoc = models.CharField(
        max_length=100,
        choices=CATEGORIES,
        verbose_name="Catégorie"
    )
    est_public = models.BooleanField(default=False, verbose_name="Public")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    taille_fichier = models.CharField(max_length=50, blank=True, editable=False)

    class Meta:
        verbose_name = "Document"
        verbose_name_plural = "Documents"
        ordering = ['-date_upload']

    def save(self, *args, **kwargs):
        # Calcul de la taille du fichier
        if self.fichier:
            size = self.fichier.size
            if size < 1024:
                self.taille_fichier = f"{size} octets"
            elif size < 1024*1024:
                self.taille_fichier = f"{round(size/1024, 1)} Ko"
            else:
                self.taille_fichier = f"{round(size/(1024*1024), 1)} Mo"
        
        super().save(*args, **kwargs)

    def __str__(self):
        return self.titredoc

    def extension(self):
        return self.fichier.name.split('.')[-1].upper()
# Galerie    

def upload_to_gallery(instance, filename):
    name, ext = os.path.splitext(filename)
    return f"gallery/{slugify(name)}{ext.lower()}"

from django.db import models
from django.core.validators import FileExtensionValidator
import os
from datetime import datetime

def upload_to_gallery(instance, filename):
    if instance.album:
        return f'gallery/albums/{instance.album.id}/{filename}'
    return f'gallery/{filename}'

class Album(models.Model):
    CATEGORIES = [
        ('formation', 'Formation'),
        ('ateliers', 'Ateliers'),
        ('conferences', 'Conférences'),
        ('autres', 'Autres'),
    ]
    
    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    categorie = models.CharField(max_length=50, choices=CATEGORIES)
    date_creation = models.DateTimeField(auto_now_add=True)
    est_publique = models.BooleanField(default=True)
    image_couverture = models.ImageField(
        upload_to='gallery/albums/covers/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])]
    )

    class Meta:
        ordering = ['-date_creation']
        verbose_name = "Album"
        verbose_name_plural = "Albums"

    def __str__(self):
        return self.titre

    @property
    def nombre_photos(self):
        return self.photos.count()

    @property
    def premiere_photo(self):
        return self.photos.first()

class Photo(models.Model):
    titre = models.CharField(max_length=200)
    image = models.ImageField(
        upload_to=upload_to_gallery,
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])],
        max_length=500
    )
    album = models.ForeignKey(
        Album, 
        on_delete=models.CASCADE, 
        related_name='photos',
        verbose_name="Album"
    
       
    )
    date_upload = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True)
    ordre = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['ordre', '-date_upload']
        verbose_name = "Photo"
        verbose_name_plural = "Photos"

    def __str__(self):
        return self.titre

    @property
    def taille_image(self):
        if self.image:
            size = self.image.size
            if size < 1024*1024:
                return f"{size//1024} Ko"
            return f"{size//(1024*1024)} Mo"
        return "0 Ko"
        
class Annonces_recrutements(models.Model):
    CATEGORIES = [
        ('annonces', 'Annonces'),
        ('recrutement', 'Recrutement'),
    ]
    
    titreannonce = models.CharField(max_length=200, verbose_name="Titre de l'annonce")
    fichierannonce = models.FileField(
        upload_to=rename_long_filename,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx','jpg']
            )
        ],
        verbose_name="Fichier",
        max_length=500  # Augmentation de la limite à 500 caractères
    )
    date_upload_ann = models.DateField(auto_now_add=False, verbose_name="Date d'upload")
    categorieannonce = models.CharField(
        max_length=100,
        choices=CATEGORIES,
        verbose_name="Catégorie"
    )
    est_public = models.BooleanField(default=False, verbose_name="Public")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    taille_fichier = models.CharField(max_length=50, blank=True, editable=False)

    class Meta:
        verbose_name = "Annonces"
        verbose_name_plural = "Annonces"
        ordering = ['-date_upload_ann']

    def save(self, *args, **kwargs):
        # Calcul de la taille du fichier
        if self.fichierannonce:
            size = self.fichierannonce.size
            if size < 1024:
                self.taille_fichier = f"{size} octets"
            elif size < 1024*1024:
                self.taille_fichier = f"{round(size/1024, 1)} Ko"
            else:
                self.taille_fichier = f"{round(size/(1024*1024), 1)} Mo"
        
        super().save(*args, **kwargs)

    def __str__(self):
        return self.titreannonce

    def extension(self):
        return self.fichierannonce.name.split('.')[-1].upper()
    
class TypeFormation(models.Model):
    type = models.CharField(max_length=200, verbose_name="Type de formation")
    couleur = models.CharField(max_length=7, help_text="Code couleur hexadécimal, ex: #FF5733", verbose_name="Couleur associée")

    class Meta:
        verbose_name = "Type de formation"
        verbose_name_plural = "Types de formation"

    def __str__(self):
        return self.type

def upload_to_formation(instance, filename):
        name, ext = os.path.splitext(filename)
        return f"gallery/{slugify(name)}{ext.lower()}"

class Formation(models.Model):
    STATUT_CHOICES = [
        ('brouillon', 'Brouillon'),
        ('publie', 'Publié'),
        ('archive', 'Archivé'),
    ]

    nom_formation = models.CharField(max_length=200, verbose_name="Nom de la formation")
    slug = models.SlugField(max_length=200, unique=True, null=True, blank=True)
    type = models.ForeignKey(TypeFormation, on_delete=models.CASCADE, verbose_name="Type de formation")
    categorie_formation = models.CharField(max_length=255, verbose_name="Catégorie formation",null=True, blank=True)
    description = HTMLField(null=True, blank=True)
    date_debut = models.DateField(auto_now_add=False, verbose_name="Date de début")
    periode = models.CharField(max_length=100, verbose_name="Période")
    lieu = models.CharField(max_length=200, verbose_name="Lieu")    
    tarif_ligne = models.CharField(max_length=100, verbose_name="Tarif en ligne")
    tarif_presentiel = models.CharField(max_length=100, verbose_name="Tarif en présentiel")
    date_mise_a_jour = models.DateTimeField(auto_now=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='brouillon')
    duree_presentielle = models.CharField(max_length=100, verbose_name="Durée en présentielle", null=True, blank=True)
    duree_en_ligne = models.CharField(max_length=100, verbose_name="Durée en ligne", null=True, blank=True)
    img_formation = models.ImageField(
        upload_to=upload_to_formation,
        verbose_name="Image de la formation",
        help_text="Formats supportés: JPG, PNG",
        blank=True,
        null=True
    )
    img_miniature = models.ImageField(
        upload_to=upload_to_formation,
        verbose_name="Image de la formation 607 x 472",
        help_text="Formats supportés: JPG, PNG",
        blank=True,
        null=True
    )

    class Meta:
        verbose_name = "Formation"
        verbose_name_plural = "Formations"
        ordering = ['-date_mise_a_jour']

    def __str__(self):
        return self.nom_formation
    
    def get_absolute_url(self):
        if not self.slug:
            return reverse('catalogue')
        return reverse('detail_formation', kwargs={'slug': self.slug})
    
    def est_publie(self):
        return self.statut == 'publie'
    
    
