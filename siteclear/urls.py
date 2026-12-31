from django.conf import settings
from django.urls import path
from django.conf.urls.static import static
from . import views
from .views import DocumentationView,GalleryView, catalogue_formation_view

urlpatterns = [
    path('',views.accueil_view, name='accueil'),

    # path('langue/<str:language_code>/', views.switch_language, name='switch_language'),

    path('api/recherche/', views.search_view, name='recherche-globale'),
    path('appui/',views.appui_view, name='appui'),
    path('renforcement/',views.renforcement_view, name='renforcement'),
    path('recherche/',views.recherche_view, name='recherche'),
    path('promotion/',views.promotion_view, name='promotion'),
    path('clear-dans-le-monde/',views.clear_world_view, name='clear-dans-le-monde'),
    path('clear-afrique-francophone/', views.clear_africa_view, name='clear-afrique-francophone'),
    path('notre-expertise/', views.notre_expertise_view, name='notre-expertise'),
    path('equipe/', views.equipe_view, name='equipe'),  
    path('gei/', views.gei_view, name='gei'),
    path('se-former-avec-clear/', views.se_former_avec_clear_view, name='se-former-avec-clear'),
    path('formation-en-ligne/', views.formation_en_ligne_view, name='formation-en-ligne'),
    path('formation-en-presentielle/', views.formation_en_presentiel_view, name='formation-en-presentielle'),
    path('appui-aux-organisations/', views.appui_organisations_view, name='appui-aux-organisations'),
    path('recherches-partager/', views.recherches_partager_view, name='recherches-partager'),
    path('renforcement-systeme/', views.renforcement_systeme_view, name='renforcement-systeme'),
   
    path('documentation/', DocumentationView.as_view(), name='documentation'),   
    
    path('multimedia/', views.GalleryView.as_view(), name='multimedia'),
    path('album/<int:pk>/', views.AlbumDetailView.as_view(), name='album_detail'),
    path('photo/<int:pk>/', views.PhotoDetailView.as_view(), name='photo_detail'),

    path('catalogue/', views.catalogue_formation_view.as_view(), name='catalogue'),
    path('formation/<slug:slug>/', views.detail_formation_view, name='detail_formation'),
    path('recherche-formations/', views.recherche_formations_view, name='recherche-formations'),
    path('categorie/<slug:categorie_slug>/', views.formations_par_categorie, name='categorie'),

    path('actualites/', views.actualites_gloable_view, name='actualites'),      
    path('actualites-a-la-une/', views.actualites_a_la_une_view, name='actualites-a-la-une'),
    path('articles/<slug:slug>/', views.articles_detail_view, name='articles'),   

   
    path('annonces/', views.Annonces_recouvrementView.as_view(), name='annonces'),
    path('contact/', views.contact_view, name='contact'),

    path('equipe.edoe/', views.edou_view, name='edoe'),
    path('equipe.amos/', views.amos_view, name='amos'),
    path('equipe.doudou/', views.doudou_view, name='doudou'),
    path('equipe.pascal/', views.pascal_view, name='pascal'),
    path('equipe.babatounde/', views.babatounde_view, name='babatounde'),
    path('equipe.ibrahim.abba/', views.ibrahim_abba_view, name='ibrahim.abba'),
    path('equipe.nassibou/', views.nassibou_view, name='nassibou'),
    path('equipe.francine/', views.francine_view, name='francine'),
    path('equipe.yayendakhte/', views.yayendakhte_view, name='yayendakhte'),
    path('equipe.gali/', views.gali_view, name='gali'),
    path('equipe.lamine.fall/', views.lamine_view, name='lamine.fall'),
    path('equipe.christian/', views.christian_view, name='christian'),
    path('equipe.fifame/', views.fifame_view, name='fifame'),
    # path('equipe.marie/', views.marie_view, name='marie'),
    # path('equipe.tsanta/', views.tsanta_view, name='tsanta'),
    path('debug/', views.debug_view, name='debug'),


    ] 

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)