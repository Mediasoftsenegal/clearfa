from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import ListView,DetailView
from django.db.models import Q
from .models import Categorie,Actualite,Documents,Photo,Annonces_recrutements,Formation,TypeFormation,Album, Photo
from django.core.cache import cache
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.utils.html import strip_tags
from django.views.generic import ListView
from django.http import JsonResponse
from django.utils import translation
from django.shortcuts import redirect
from django.http import HttpResponseRedirect
from datetime import date
from html import unescape
from django.urls import reverse
from django.utils.text import Truncator

def debug_view(request):
    """Vue pour debugger les problèmes"""
    return JsonResponse({
        'status': 'OK',
        'message': 'Server is running',
        'method': request.method,
        'path': request.path
    })

def search_view(request):
    """Recherche globale du site (JSON), appelée par la barre de recherche."""
    query = request.GET.get('q', '').strip()
    results = []

    if query:
        actualites = Actualite.objects.filter(est_publie=True).filter(
            Q(titre__icontains=query) | Q(contenu__icontains=query)
        ).order_by('-date_publication')[:5]
        for act in actualites:
            results.append({
                'title': act.titre,
                'description': resume_texte(act.contenu),
                'url': reverse('articles', kwargs={'slug': act.slug}),
                'type': 'Actualité'
            })

        documents = Documents.objects.filter(est_public=True).filter(
            Q(titredoc__icontains=query) | Q(description__icontains=query)
        ).order_by('-date_upload')[:5]
        for doc in documents:
            results.append({
                'title': doc.titredoc,
                'description': resume_texte(doc.description),
                'url': doc.fichier.url if doc.fichier else reverse('documentation'),
                'type': 'Document'
            })

        formations = Formation.objects.filter(statut='publie', slug__isnull=False).exclude(slug='').filter(
            Q(nom_formation__icontains=query) | Q(description__icontains=query)
        )[:5]
        for form in formations:
            results.append({
                'title': form.nom_formation,
                'description': resume_texte(form.description),
                'url': form.get_absolute_url(),
                'type': 'Formation'
            })

    return JsonResponse({'results': results})


def resume_texte(contenu, longueur=150):
    """Extrait en texte simple d'un contenu HTML."""
    return Truncator(unescape(strip_tags(contenu or '')).strip()).chars(longueur)

# Create your views here.   
def accueil_view(request):
      # Récupérer les 5 derniers articles 
    dernier_articles = Actualite.objects.filter(est_publie=True).order_by('-date_publication')[:3]
   
    # slider vue
    slider_actualites = Actualite.objects.filter(
        est_publie=True,
        image_slider__isnull=False
    ).exclude(image_slider='').order_by('-date_publication')[:10]
 
    # Debug
    # print(f"Nombre d'actualités chargées : {slider_actualites.count()}")
    # for a in slider_actualites:
    #     print(f"- {a.titre} : {a.image_slider.url if a.image_slider else 'Pas d\'image'}")
                               
    return render(request, 'accueil.html',
    {
        'dernier_articles':dernier_articles,
        'slider_actualites': slider_actualites
        })
@csrf_exempt
def upload_image(request):
    if request.method == 'POST' and request.FILES.get('file'):
        image = request.FILES['file']
        # Traitez et enregistrez l'image ici
        return JsonResponse({'location': image.url})
    return JsonResponse({'error': 'Erreur de téléchargement'}, status=400)

def appui_view(request):
    return render(request,'appui.html')
def renforcement_view(request):
    return render(request,'renforcement.html')
def recherche_view(request):
    return render(request,'recherche.html')
def promotion_view(request):
    return render(request,'promotion.html')
def catalogue_view(request):
    return render(request,'ressources/catalogue.html')
def clear_world_view(request):
    return render(request,'qui-sommes-nous/clear-dans-le-monde.html')
def clear_africa_view(request):
    return render(request,'qui-sommes-nous/clear-afrique-francophone.html')
def notre_expertise_view(request):
    return render(request,'qui-sommes-nous/notre-expertise.html')
def equipe_view(request):
    return render(request,'qui-sommes-nous/equipe.html')
def gei_view(request):
    return render(request,'qui-sommes-nous/gei.html')
def se_former_avec_clear_view(request):
    return render(request,'prestations/se-former-avec-clear.html')
def formation_en_ligne_view(request):
    return render(request,'prestations/formation-en-ligne.html')
def formation_en_presentiel_view(request):
    return render(request,'prestations/formation-en-presentiel.html')
def appui_organisations_view(request):
    return render(request,'prestations/appui-aux-organisations.html')
def recherches_partager_view(request):
    return render(request,'prestations/recherches-partager.html')
def renforcement_systeme_view(request):
    return render(request,'prestations/renforcement-systeme.html')

class DocumentationView(ListView):
    model = Documents
    template_name = 'ressources/documentation.html'
    context_object_name = 'documents'
    paginate_by = 10

    def get_queryset(self):
        queryset = Documents.objects.filter(est_public=True)
        
        # Filtre par catégorie
        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(categoriedoc=category)
        
        # Recherche par mot-clé
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(titredoc__icontains=search) |
                Q(description__icontains=search)
            )
        
        return queryset.order_by('-date_upload')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_doc'] = Documents.objects.filter(est_public=True).count()
        context['categories'] = Documents.CATEGORIES
        return context

def multimedia_view(request):
    return render(request,'ressources/multimedia.html')

def categorie_detail(request, categorie_id):
    categorie = get_object_or_404(Categorie, pk=categorie_id)
    articles = Categorie.actualites.all()  # Avec related_name='actualites'
    return render(request, 'template.html', {'articles': articles})

def clean_content(contenu):
    return strip_tags(contenu)

def actualites_gloable_view(request):
    articles_actu  = Actualite.objects.filter(est_publie=True).order_by('-date_publication')
    paginator = Paginator(articles_actu,9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request,'actualites/actualites.html', {'page_obj': page_obj}) 
    
def actualites_a_la_une_view(request):
    return redirect('actualites')

def articles_detail_view(request, slug):
    # Récupère l'article sélectionné
    article = get_object_or_404(Actualite, slug=slug, est_publie=True)

    # Récupère les 5 derniers articles (excluant l'article actuel)
    derniers_articles = Actualite.objects.filter(est_publie=True).exclude(id=article.id)\
                                   .order_by('-date_publication')[:3]
    
    context = {
        'article': article,
        'derniers_articles': derniers_articles
    }
    return render(request, 'actualites/articles.html', context)


class GalleryView(ListView):
    model = Album
    template_name = 'ressources/multimedia.html'
    context_object_name = 'albums'
    
    def get_queryset(self):
        return Album.objects.filter(est_publique=True).prefetch_related('photos')

class AlbumDetailView(DetailView):
    model = Album
    template_name = 'ressources/album_detail.html'
    context_object_name = 'album'
    
    def get_queryset(self):
        return Album.objects.filter(est_publique=True).prefetch_related('photos')

class PhotoDetailView(DetailView):
    model = Photo
    template_name = 'ressources/photo_detail.html'
    context_object_name = 'photo'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        album_photos = Photo.objects.filter(album=self.object.album).order_by('ordre', '-date_upload')
        context['album_photos'] = album_photos
        return context

def annonces_view(request):
    return render(request,'opportinuites/annonces.html')
def recrutement_view(request):
    return render(request,'opportinuites/recrutement.html')
def contact_view(request):
    return render(request,'contact.html')
def edou_view(request):
    return render(request,'equipe/edoe.html')
def amos_view(request):
    return render(request,'equipe/amos.html')
def doudou_view(request):
    return render(request,'equipe/doudou.html')
def pascal_view(request):
    return render(request,'equipe/pascal.html')
def babatounde_view(request):
    return render(request,'equipe/babatounde.html')
def ibrahim_abba_view(request):
    return render(request,'equipe/ibrahim_adda.html')
def nassibou_view(request):
    return render(request,'equipe/nassibou.html')
def fifame_view(request):
    return render(request,'equipe/fifame.html')
def francine_view(request):
    return render(request,'equipe/francine.html')
def yayendakhte_view(request):
    return render(request,'equipe/yayendakhte.html')
def gali_view(request):
    return render(request,'equipe/gali.html')
def lamine_view(request):
    return render(request,'equipe/lamine_fall.html')
def christian_view(request):
    return render(request,'equipe/christian.html')
def marie_view(request):
    return render(request,'equipe/marie.html')
def tsanta_view(request):
    return render(request,'equipe/tsanta.html')

class Annonces_recouvrementView(ListView):
    model = Annonces_recrutements
    template_name = 'opportinuites/annonces.html'
    context_object_name = 'annonces_recrutements'
    paginate_by = 10

    def get_queryset(self):
        queryset = Annonces_recrutements.objects.filter(est_public=True)
        
        # Filtre par catégorie
        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(categorieannonce=category)
        
        # Recherche par mot-clé
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(titreannonce__icontains=search) |
                Q(description__icontains=search)
            )
        
        return queryset.order_by('-date_upload_ann')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_annonces'] = Annonces_recrutements.objects.filter(est_public=True).count()
        context['categories'] = Annonces_recrutements.CATEGORIES
        return context

class catalogue_formation_view(ListView):
    """
    Page principale des formations : reprend le modèle FGC
    (bannière > points forts > toutes les formations), avec une seule
    liste unifiée de Formation, badge coloré par TypeFormation.
    """
    model = Formation
    template_name = 'ressources/catalogue.html'
    context_object_name = 'formations'
    paginate_by = 6

    def get_queryset(self):
        # Le catalogue public ne montre jamais que les formations publiées
        # (avant: ?statut=brouillon dans l'URL permettait de contourner ça)
        queryset = Formation.objects.filter(statut='publie')

        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(nom_formation__icontains=search) |
                Q(description__icontains=search)
            )

        type_formation = self.request.GET.get('type')
        if type_formation and type_formation.isdecimal():
            queryset = queryset.filter(type_id=type_formation)

        categorie = self.request.GET.get('categorie')
        if categorie:
            queryset = queryset.filter(categorie_formation=categorie)

        sort = self.request.GET.get('sort', '-date_mise_a_jour')
        if sort == 'nom':
            queryset = queryset.order_by('nom_formation')
        elif sort == 'debut':
            queryset = queryset.order_by('date_debut')
        else:
            queryset = queryset.order_by('-date_mise_a_jour')

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        formations_publiees = Formation.objects.filter(statut='publie')

        context['total_formations'] = formations_publiees.count()
        context['types_formation'] = TypeFormation.objects.all()
        context['categories_formation'] = formations_publiees.exclude(
            categorie_formation__isnull=True
        ).exclude(
            categorie_formation__exact=''
        ).values_list('categorie_formation', flat=True).distinct()

        # "Points forts" : jusqu'à 3 formations à venir, triées par date de début.
        points_forts = list(
            formations_publiees.filter(
                date_debut__gte=date.today()
            ).order_by('date_debut')[:3]
        )

        # S'il n'y a pas assez de formations à venir, on complète avec
        # les formations les plus récemment mises à jour.
        if len(points_forts) < 3:
            ids_deja_pris = [f.id for f in points_forts]
            complement = formations_publiees.exclude(
                id__in=ids_deja_pris
            ).order_by('-date_mise_a_jour')[:3 - len(points_forts)]
            points_forts += list(complement)

        context['points_forts'] = points_forts

        return context


def detail_formation_view(request, slug):
    formation = get_object_or_404(Formation, slug=slug, statut='publie')

    formations_similaires = Formation.objects.filter(
        type=formation.type,
        statut='publie'
    ).exclude(id=formation.id).order_by('-date_mise_a_jour')[:3]

    context = {
        'formation': formation,
        'formations_similaires': formations_similaires,
    }
    return render(request, 'ressources/detail_formation.html', context)


def recherche_formations_view(request):
    query = request.GET.get('q')
    formations = Formation.objects.filter(statut='publie')
    if query:
        formations = formations.filter(
            Q(nom_formation__icontains=query) |
            Q(description__icontains=query)
        ).distinct()
    context = {
        'formations': formations,
        'query': query,
    }
    return render(request, 'ressources/recherche_formation.html', context)


def formations_par_categorie(request, categorie_slug):
    """
    Formations filtrées par categorie_formation (ex: 'a-la-carte', 'sur-mesure').
    Corrigé : il n'existe pas de modèle Categorie ni de champ `formateur`
    dans Formation, le filtre se fait directement sur le CharField
    `categorie_formation`.
    """
    categorie = categorie_slug.replace('-', ' ')
    formations = Formation.objects.filter(
        categorie_formation__iexact=categorie,
        statut='publie'
    ).order_by('-date_mise_a_jour')

    context = {
        'categorie': categorie,
        'formations': formations,
    }
    return render(request, 'ressources/formations_categorie.html', context)

# def switch_language(request, language_code):
#     """
#     Vue pour changer la langue du site
#     """
#     supported_languages = ['fr', 'en']
    
#     if language_code in supported_languages:
#         # Activer la langue
#         translation.activate(language_code)
#         request.session[translation.LANGUAGE_SESSION_KEY] = language_code
        
#         # Rediriger vers la page précédente ou l'accueil
#         referer = request.META.get('HTTP_REFERER')
#         if referer:
#             return HttpResponseRedirect(referer)
#         else:
#             return redirect('accueil')
    
#     return redirect('accueil')
