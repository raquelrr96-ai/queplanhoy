#!/usr/bin/env python3
"""Generador de Sitio Estático (SSG) para ¿Qué Plan Hoy? (queplanhoy.es).

Diseño editorial limpio inspirado en revistas urbanas (Time Out, Madrid Secreto, Traveler):
  - /index.html (Portada general)
  - /madrid/, /barcelona/, /valencia/, /sevilla/, /toledo/ (Páginas de ciudad)
  - /<ciudad>/<slug>/ (Páginas de cada guía con índice rápido, mapa interactivo, datos prácticos y Schema.org)
  - /mapa/ (Mapa interactivo general con todos los planes geolocalizados y enlace directo al pin en Google Maps)
  - /sobre-nosotros/ (Página de criterio editorial)
"""

from datetime import date, datetime, timezone
import email.utils
import glob
import html
import json
import os
import re
import shutil
import subprocess
import urllib.parse

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTICLES_FILE = os.path.join(BASE_DIR, "data", "articles.json")
PUBLIC_DIR = os.path.join(BASE_DIR, "public")
SITE_URL = "https://queplanhoy.es"

CITIES = {
    "Madrid": {
        "slug": "madrid",
        "lat": 40.4168,
        "lng": -3.7038,
        "zoom": 12,
        "ogImage": "images/venues/madrid-parque-capricho.jpg",
        "selectorImage": "images/venues/madrid-palacio-cristal-retiro-2.jpg",
        "h1": "Planes en Madrid: qué hacer hoy y este fin de semana fuera de lo típico",
        "metaTitle": (
            "Planes en Madrid Hoy y Este Fin de Semana (2026): Gratis, Pareja y"
            " Originales | Qué Plan Hoy"
        ),
        "metaDesc": (
            "¿Buscas qué plan hacer en Madrid hoy o este fin de semana? Guía"
            " actualizada con jardines secretos gratis, planes si llueve, citas"
            " en pareja y rutas por menos de 10 € con mapa."
        ),
        "intro": (
            "Rutas explicadas paso a paso, ferias históricas, jardines secretos"
            " y citas originales en Madrid con direcciones exactas, paradas de"
            " Metro, mapa interactivo y precios reales."
        ),
        "neighborhoods": [
            "Madrid de los Austrias y La Latina",
            "Alameda de Osuna",
            "Malasaña y Chueca",
            "Barrio de las Letras y Lavapiés",
            "Retiro y Paseo del Arte",
        ],
        "seoText": (
            "Encontrar planes en Madrid que salgan de las terrazas masificadas"
            " de Gran Vía o Sol es mucho más fácil cuando combinas patrimonio"
            " histórico poco conocido con barrios con vida propia. En esta guía"
            " reunimos desde recorridos completos por jardines históricos como"
            " el Parque de El Capricho o el Jardín del Príncipe de Anglona"
            " hasta alternativas a cubierto para días de lluvia (como el Salón"
            " de Baile del Museo Cerralbo, el Invernadero de Atocha o el Cine"
            " Doré por 3 €) y citas en pareja diferentes con talleres de"
            " cerámica y vino o jazz en directo."
        ),
        "faqs": [
            {
                "question": "¿Qué planes gratis se pueden hacer en Madrid este fin de semana?",
                "answer": (
                    "Entre los mejores planes gratuitos en Madrid destacan la"
                    " ruta completa por el Parque de El Capricho en Alameda de"
                    " Osuna (abierto sábados, domingos y festivos con entrada"
                    " libre), el Jardín del Príncipe de Anglona en La Latina,"
                    " el Invernadero de Cristal de Arganzuela y la visita al"
                    " Museo Cerralbo en su horario gratuito de jueves por la"
                    " tarde y domingos."
                ),
            },
            {
                "question": "¿Qué hacer en Madrid hoy si llueve y quieres un plan a cubierto?",
                "answer": (
                    "Si llueve en Madrid puedes refugiarte bajo la bóveda"
                    " acristalada de la Galería de Cristal del Palacio de"
                    " Cibeles, recorrer el Salón de Baile del Museo Cerralbo"
                    " (3 €) o el Palacio de Liria, merendar en el Café del"
                    " Jardín del Museo del Romanticismo o ver cine clásico en"
                    " versión original en el Cine Doré (Filmoteca Española) por"
                    " 3 €."
                ),
            },
            {
                "question": "¿Qué planes originales en pareja hay en Madrid para salir de la típica cena?",
                "answer": (
                    "Para una cita diferente en Madrid recomendamos un taller"
                    " de cerámica y vino de dos horas en Malasaña o Lavapiés,"
                    " un concierto íntimo de cuerda o jazz en directo a"
                    " medianoche en el histórico Café Central (Plaza del Ángel)"
                    " o un paseo al atardecer entre los templetes y el"
                    " laberinto del Parque de El Capricho."
                ),
            },
        ],
    },
    "Barcelona": {
        "slug": "barcelona",
        "lat": 41.3985,
        "lng": 2.1615,
        "zoom": 12,
        "ogImage": "images/venues/bcn-laberint-horta.jpg",
        "selectorImage": "images/venues/bcn-palau-nacional-mnac.jpg",
        "h1": "Planes en Barcelona: miradores, jardines secretos y citas sin colas",
        "metaTitle": (
            "Planes en Barcelona Hoy y Este Fin de Semana (2026): Gratis,"
            " Miradores y Pareja | Qué Plan Hoy"
        ),
        "metaDesc": (
            "¿Qué plan hacer en Barcelona este fin de semana o hoy? Guías paso"
            " a paso por el Laberinto de Horta, miradores sin colas en"
            " Montjuïc, jardines gratis y citas originales en pareja."
        ),
        "intro": (
            "Una Barcelona lejos de las aglomeraciones: desde jardines"
            " neoclásicos gratuitos y rutas por el Born y Montjuïc hasta"
            " miradores tranquilos con vistas al Mediterráneo."
        ),
        "neighborhoods": [
            "Horta-Guinardó",
            "Montjuïc y Poble-sec",
            "El Born y Ciutat Vella",
            "Eixample y Sant Antoni",
            "Sarrià-Sant Gervasi",
        ],
        "seoText": (
            "Más allá de las Ramblas y la Sagrada Familia, Barcelona esconde"
            " palacetes, jardines históricos y miradores donde todavía se"
            " respira calma local. En nuestras guías de Barcelona encontrarás"
            " itinerarios detallados con paradas de Metro, horarios gratuitos"
            " verificados (como los domingos tarde en el Laberinto de Horta o"
            " los Jardines de Laribal en Montjuïc) y planes románticos por el"
            " Recinto Modernista de Sant Pau."
        ),
        "faqs": [
            {
                "question": "¿Qué planes gratis hacer en Barcelona este fin de semana sin masificaciones?",
                "answer": (
                    "Puedes recorrer gratis los Jardines de Laribal y el Teatre"
                    " Grec en Montjuïc, visitar el Parque del Laberinto de"
                    " Horta (gratuito miércoles y domingos por la tarde), o"
                    " explorar el yacimiento del Mercat del Born y las"
                    " callejuelas medievales de Sant Pere."
                ),
            },
            {
                "question": "¿Cuáles son los mejores miradores alternativos de Barcelona?",
                "answer": (
                    "Para evitar las aglomeraciones de los Búnkers del Carmel,"
                    " te recomendamos las terrazas ajardinadas de Montjuïc"
                    " junto a la Fundació Miró, los jardines del Mirador del"
                    " Alcalde y el entorno alto del Parque del Laberinto de"
                    " Horta al pie de Collserola."
                ),
            },
        ],
    },
    "Valencia": {
        "slug": "valencia",
        "lat": 39.4699,
        "lng": -0.3763,
        "zoom": 12,
        "ogImage": "images/venues/vlc-albufera-atardecer-dorado.jpg",
        "selectorImage": "images/cities/valencia-selector.jpg",
        "h1": "Planes en Valencia: L'Albufera, jardines secretos y cultura local",
        "metaTitle": (
            "Planes en Valencia Hoy y Este Fin de Semana (2026): Gratis,"
            " Albufera y Pareja | Qué Plan Hoy"
        ),
        "metaDesc": (
            "¿Qué plan hacer en Valencia hoy o este fin de semana? Cómo ir a"
            " L'Albufera y El Palmar en autobús por 2 €, Jardines de Monforte,"
            " rutas gratis y bodegas de El Cabanyal."
        ),
        "intro": (
            "Escapadas paso a paso en autobús urbano a L'Albufera, jardines"
            " neoclásicos escondidos y tapeo en las bodegas históricas de El"
            " Cabanyal."
        ),
        "neighborhoods": [
            "Parque Natural de L'Albufera y El Palmar",
            "Ciutat Vella y El Carmen",
            "Jardines de Monforte y Alameda",
            "El Cabanyal y Canyamelar",
            "Ruzafa",
        ],
        "seoText": (
            "Valencia permite pasar en menos de media hora de un jardín"
            " romántico del siglo XIX en pleno centro a los arrozales y"
            " embarcaderos de L'Albufera en autobús público. Todas nuestras"
            " rutas incluyen líneas exactas de EMT, precios reales y mapa"
            " interactivo del recorrido."
        ),

        "faqs": [
            {
                "question": "¿Cómo ir del centro de Valencia a L'Albufera y El Palmar en transporte público?",
                "answer": (
                    "La línea 24 de los autobuses rojos de la EMT conecta el"
                    " centro de Valencia (Puerta de la Mar / Navarro Reverter)"
                    " con el embarcadero de la Gola de Pujol y el pueblo de El"
                    " Palmar por el precio de un billete urbano (2 € o bono"
                    " SUMA)."
                ),
            },
            {
                "question": "¿Qué planes gratis y tranquilos hacer en Valencia?",
                "answer": (
                    "Destacan los Jardines de Monforte (un jardín neoclásico"
                    " gratuito con estatuas de mármol y estanques), el Centro"
                    " Cultural Bancaja, el claustro gótico del Centre del"
                    " Carme (CCCC) y un paseo al atardecer por las casas"
                    " modernistas de El Cabanyal."
                ),
            },
        ],
    },
    "Sevilla": {
        "slug": "sevilla",
        "lat": 37.3891,
        "lng": -5.9845,
        "zoom": 13,
        "ogImage": "images/venues/sev-patio-santa-cruz.jpg",
        "selectorImage": "images/cities/sevilla-selector.jpg",
        "h1": "Planes en Sevilla: casas-palacio, patios ocultos y rutas al atardecer",
        "metaTitle": (
            "Planes en Sevilla Hoy y Este Fin de Semana (2026): Gratis, Patios"
            " y Pareja | Qué Plan Hoy"
        ),
        "metaDesc": (
            "¿Qué plan hacer en Sevilla hoy o este fin de semana? Descubre"
            " planes gratis y en pareja: Palacio de los Marqueses de la Algaba,"
            " Calle Feria, patios ocultos, Triana y Santa Cruz."
        ),
        "intro": (
            "Palacios mudéjares gratuitos, mercadillos históricos, patios"
            " silenciosos y rutas al anochecer por la antigua judería y Triana."
        ),
        "neighborhoods": [
            "Calle Feria y Macarena",
            "Barrio de Santa Cruz y Judería",
            "Triana",
            "Parque de María Luisa",
            "Arenal y Museo",
        ],
        "seoText": (
            "Para disfrutar de Sevilla sin colas ni precios inflados, nuestras"
            " guías se centran en casas-palacio mudéjares y renacentistas de"
            " acceso gratuito o muy económico (como el Palacio de los Marqueses"
            " de la Algaba o la Casa de Salinas), combinadas con el tapeo"
            " tradicional del Mercado de la Calle Feria y paseos al caer el sol."
        ),
        "faqs": [
            {
                "question": "¿Qué palacios y patios se pueden visitar gratis en Sevilla?",
                "answer": (
                    "El Palacio de los Marqueses de la Algaba (junto al Mercado"
                    " de la Calle Feria) ofrece entrada completamente gratuita"
                    " a su patio mudéjar y su centro de arte mudéjar. También"
                    " es gratuito pasear por el entorno del Pabellón Mudéjar en"
                    " la Plaza de América y las plazuelas escondidas de Santa"
                    " Cruz."
                ),
            },
            {
                "question": "¿Qué hacer en Sevilla en pareja para una cita tranquila?",
                "answer": (
                    "Un recorrido de mañana o media tarde por los patios de"
                    " Santa Cruz y la Casa de Salinas, seguido de un paseo al"
                    " atardecer por la orilla de Triana (Calle Betis) o el"
                    " Jardín de los Leones del Parque de María Luisa."
                ),
            },
        ],
    },
    "Toledo": {
        "slug": "toledo",
        "lat": 39.8581,
        "lng": -4.0226,
        "zoom": 14,
        "ogImage": "images/venues/tol-panoramica-noche.jpg",
        "selectorImage": "images/cities/toledo-selector.jpg",
        "h1": "Planes en Toledo: rutas por el Tajo, cobertizos y escapadas de noche",
        "metaTitle": (
            "Planes en Toledo Hoy y Este Fin de Semana (2026): Gratis, Pareja y"
            " Noche | Qué Plan Hoy"
        ),
        "metaDesc": (
            "¿Qué plan hacer en Toledo hoy o este fin de semana? Guía completa"
            " de la Senda Ecológica del Tajo, ruta de cobertizos de noche,"
            " miradores gratis y planes en pareja a 33 min de Madrid."
        ),
        "intro": (
            "A 33 minutos en tren desde Madrid: rutas a pie por el cañón del"
            " Tajo, pasadizos iluminados de noche y rincones fuera de lo"
            " turístico."
        ),
        "neighborhoods": [
            "Senda Ecológica del Río Tajo",
            "Zona Conventual y Cobertizos",
            "Judería Mayor y San Martín",
            "Cerro del Bú y Valle de Toledo",
            "Alcántara y Casco Histórico",
        ],
        "seoText": (
            "Toledo cambia por completo cuando te sales del eje comercial de"
            " Zocodover o cuando cae la tarde y se marchan las excursiones de"
            " día. Aquí tienes desde la ruta completa a pie por la Senda"
            " Ecológica del Tajo entre los puentes medievales de Alcántara y"
            " San Martín hasta planes nocturnos en pareja por los cobertizos"
            " conventuales iluminados."
        ),
        "faqs": [
            {
                "question": "¿Cuál es la mejor ruta gratis para hacer a pie en Toledo?",
                "answer": (
                    "La Senda Ecológica del Tajo es un recorrido gratuito y"
                    " llano de unos 5 kilómetros que bordea el cañón del río"
                    " desde el Puente de Alcántara hasta el Puente de San"
                    " Martín, ofreciendo las mejores vistas de la roca de"
                    " Toledo sin multitudes."
                ),
            },
            {
                "question": "¿Qué hacer en Toledo de noche y en pareja?",
                "answer": (
                    "Al anochecer recomendamos ver la puesta de sol sobre la"
                    " ciudad desde el Cerro del Bú o el Valle, recorrer en"
                    " silencio los cobertizos medievales (Santo Domingo el"
                    " Real, Santa Clara) bajo los faroles de forja y cruzar el"
                    " Puente de San Martín iluminado."
                ),
            },
        ],
    },
}


def render_head(
    title: str,
    description: str,
    canonical_url: str,
    root_prefix: str,
    json_ld_list: list,
    og_image: str = "",
    include_leaflet: bool = False,
    og_type: str = "website",
    robots: str = "index, follow, max-image-preview:large",
) -> str:
  ld_scripts = "\n".join(
      '<script type="application/ld+json">\n'
      + json.dumps(ld, ensure_ascii=False, indent=2)
      + "\n</script>"
      for ld in json_ld_list
  )
  resolved_og_image = (
      og_image
      if og_image
      else f"{SITE_URL}/images/planes-este-fin-de-semana-madrid-feria-barroca.jpg"
  )
  og_img_tag = (
      f'<meta property="og:image" content="{html.escape(resolved_og_image)}" />\n'
      f'  <meta property="og:image:width" content="1280" />\n'
      f'  <meta property="og:image:height" content="853" />\n'
      f'  <meta name="twitter:card" content="summary_large_image" />\n'
      f'  <meta name="twitter:title" content="{html.escape(title)}" />\n'
      f'  <meta name="twitter:description" content="{html.escape(description)}" />\n'
      f'  <meta name="twitter:image" content="{html.escape(resolved_og_image)}" />'
  )
  leaflet_tags = ""
  if include_leaflet:
    leaflet_tags = """
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" crossorigin="" />
  <link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css" crossorigin="" />
  <link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css" crossorigin="" />
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" crossorigin=""></script>
  <script src="https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js" crossorigin=""></script>"""
  return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="google-site-verification" content="r39_brjoi72KrHzBWebcsqi7PAGZnM9J0CL_H2ydaHY" />
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}" />
  <meta name="robots" content="{robots}" />
  <meta name="theme-color" content="#c84b31" />
  <link rel="icon" href="/favicon.ico?v=20261010d" sizes="48x48" />
  <link rel="icon" href="/favicon.svg?v=20261010d" type="image/svg+xml" />
  <link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png?v=20261010d" />
  <link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png?v=20261010d" />
  <link rel="icon" type="image/png" sizes="192x192" href="/favicon-192x192.png?v=20261010d" />
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=20261010d" />
  <link rel="manifest" href="/site.webmanifest" />
  <link rel="canonical" href="{canonical_url}" />
  <link rel="alternate" hreflang="es-ES" href="{canonical_url}" />
  <link rel="alternate" hreflang="es" href="{canonical_url}" />
  <link rel="alternate" type="application/rss+xml" title="Qué Plan Hoy - Guías y Planes" href="{SITE_URL}/feed.xml" />
  <meta property="og:locale" content="es_ES" />
  <meta property="og:site_name" content="Qué Plan Hoy" />
  <meta property="og:title" content="{html.escape(title)}" />
  <meta property="og:description" content="{html.escape(description)}" />
  <meta property="og:type" content="{og_type}" />
  <meta property="og:url" content="{canonical_url}" />
  {og_img_tag}
  <link rel="sitemap" type="application/xml" title="Sitemap" href="{root_prefix}sitemap.xml" />

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,600;0,700;1,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="{root_prefix}index.css?v=20261102b" />{leaflet_tags}
  <script nowprocket data-noptimize="1" data-cfasync="false" data-wpfc-render="false" seraph-accel-crit="1" data-no-defer="1" data-cmp-ab="2">
    (function () {{
        var script = document.createElement("script");
        script.async = 1;
        script.setAttribute("data-cmp-ab","2");
        script.src = 'https://emrldtp.com/NTgxMzAy.js?t=581302';
        document.head.appendChild(script);
    }})();
  </script>
  {ld_scripts}
</head>"""


def render_header(root_prefix: str, active_city: str = "all") -> str:
  nav_items = [
      (
          "all",
          "Inicio",
          f"{root_prefix}" if root_prefix else "./",
      ),
      ("Madrid", "Madrid", f"{root_prefix}madrid/"),
      ("Barcelona", "Barcelona", f"{root_prefix}barcelona/"),
      ("Valencia", "Valencia", f"{root_prefix}valencia/"),
      ("Sevilla", "Sevilla", f"{root_prefix}sevilla/"),
      ("Toledo", "Toledo", f"{root_prefix}toledo/"),
      ("mapa", "🗺️ Mapa de Planes", f"{root_prefix}mapa/"),
  ]
  links_html = []
  for key, label, href in nav_items:
    active_cls = " active" if key == active_city else ""
    links_html.append(
        f'<a href="{href}" class="city-filter-btn{active_cls}"'
        f' id="nav-{key.lower()}">{label}</a>'
    )

  return f"""
  <header class="site-header">
    <div class="header-inner">
      <a href="{root_prefix if root_prefix else './'}" class="brand-logo" id="brand-home-link" style="display:flex;align-items:center;gap:0.55rem;">
        <img src="/favicon.svg?v=20261010d" alt="" width="30" height="30" style="border-radius:7px;flex-shrink:0;box-shadow:0 2px 6px rgba(15,23,42,0.22);" />

        <span style="display:flex;flex-direction:column;">
          <span class="brand-name">¿Qué<span>Plan</span>Hoy?</span>
          <span class="brand-tagline">Guía de planes originales</span>
        </span>
      </a>
      <nav class="city-nav" aria-label="Navegación por ciudades">
        {''.join(links_html)}
      </nav>
    </div>
  </header>"""


def render_footer(root_prefix: str) -> str:
  return f"""
  <footer class="site-footer">
    <div style="max-width: var(--container-max); margin: 0 auto; display: flex; flex-direction: column; gap: 0.75rem; align-items: center;">
      <div style="font-family: var(--font-serif); font-size: 1.25rem; color: var(--ink-primary); font-weight: 700; display: flex; align-items: center; gap: 0.45rem;">
        <img src="/favicon.svg" alt="" width="24" height="24" style="border-radius:6px;" />
        <span>¿Qué<span style="color: var(--terracotta); font-style: italic;">Plan</span>Hoy?</span>
      </div>
      <p>Guía independiente de planes diferentes, gratuitos y citas en pareja con direcciones, mapa interactivo y precios reales.</p>
      <nav aria-label="Enlaces de ciudades y criterio editorial" style="display: flex; gap: 1.15rem; flex-wrap: wrap; justify-content: center; margin-top: 0.25rem;">
        <a href="{root_prefix}madrid/" style="color: var(--ink-secondary); text-decoration: none; font-weight: 600;">Madrid</a>
        <a href="{root_prefix}barcelona/" style="color: var(--ink-secondary); text-decoration: none; font-weight: 600;">Barcelona</a>
        <a href="{root_prefix}valencia/" style="color: var(--ink-secondary); text-decoration: none; font-weight: 600;">Valencia</a>
        <a href="{root_prefix}sevilla/" style="color: var(--ink-secondary); text-decoration: none; font-weight: 600;">Sevilla</a>
        <a href="{root_prefix}toledo/" style="color: var(--ink-secondary); text-decoration: none; font-weight: 600;">Toledo</a>
        <span>·</span>
        <a href="{root_prefix}mapa/" style="color: var(--terracotta); text-decoration: none; font-weight: 700;">🗺️ Mapa de Planes</a>
        <span>·</span>
        <a href="{root_prefix}sobre-nosotros/" style="color: var(--ink-secondary); text-decoration: none; font-weight: 600;">Sobre nosotros</a>
        <span>·</span>
        <a href="{root_prefix}privacidad-y-cookies/" style="color: var(--ink-secondary); text-decoration: none; font-weight: 600;">Privacidad y Cookies</a>
        <span>·</span>
        <button type="button" onclick="window.openCookieBanner && window.openCookieBanner()" style="background:none;border:none;padding:0;font:inherit;color:var(--ink-secondary);font-weight:600;cursor:pointer;text-decoration:underline;">Configurar cookies</button>
      </nav>
      <p style="font-size: 0.78rem; margin-top: 0.5rem;">© {date.today().year} Qué Plan Hoy</p>
    </div>
  </footer>

  <div id="qph-cookie-banner" role="dialog" aria-live="polite" aria-label="Aviso de cookies" style="display:none;position:fixed;bottom:0.85rem;left:0.85rem;right:0.85rem;max-width:620px;margin:0 auto;background:var(--bg-elevated, #fff);border:1px solid var(--border-subtle, #e5e0d5);border-radius:14px;box-shadow:0 14px 36px rgba(28,25,23,0.22);padding:1rem 1.15rem;z-index:9999;font-family:var(--font-sans, sans-serif);">
    <div style="display:flex;flex-direction:column;gap:0.8rem;">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:0.5rem;">
        <p style="margin:0;font-size:0.83rem;line-height:1.48;color:var(--ink-secondary, #57534e);">
          🍪 Usamos cookies técnicas y de colaboradores (como Tiqets) para que la web funcione y medir las reservas desde nuestras guías. Puedes aceptarlas y seguir viendo todos los planes o mantener solo las necesarias.
        </p>
        <button type="button" id="qph-cookie-close" aria-label="Cerrar aviso de cookies" style="background:none;border:none;color:var(--ink-muted, #78716c);font-size:1.1rem;line-height:1;padding:0.15rem 0.3rem;cursor:pointer;flex-shrink:0;">✕</button>
      </div>
      <div style="display:flex;gap:0.6rem;align-items:center;justify-content:space-between;flex-wrap:wrap;">
        <a href="{root_prefix}privacidad-y-cookies/" style="color:var(--ink-muted, #78716c);font-size:0.74rem;text-decoration:underline;">Más info sobre privacidad</a>
        <div style="display:flex;gap:0.55rem;flex:1;justify-content:flex-end;min-width:230px;">
          <button type="button" id="qph-cookie-reject" style="flex:1;max-width:160px;min-height:42px;background:var(--bg-sand, #f5f2eb);color:var(--ink-primary, #1c1917);border:1px solid var(--border-subtle, #e5e0d5);padding:0.55rem 0.85rem;border-radius:9px;font-size:0.82rem;font-weight:600;cursor:pointer;">Solo necesarias</button>
          <button type="button" id="qph-cookie-accept" style="flex:1;max-width:170px;min-height:42px;background:var(--terracotta, #c84b31);color:#fff;border:1px solid var(--terracotta, #c84b31);padding:0.55rem 0.95rem;border-radius:9px;font-size:0.84rem;font-weight:700;cursor:pointer;">Aceptar y continuar</button>
        </div>
      </div>
    </div>
  </div>
  <script>
    (function() {{
      var KEY = 'qph_cookie_consent_v1';
      var banner = document.getElementById('qph-cookie-banner');
      if (!banner) return;
      function hideBanner() {{ banner.style.display = 'none'; }}
      function showBanner() {{ banner.style.display = 'block'; }}
      function handleChoice(val) {{
        try {{ localStorage.setItem(KEY, val); }} catch (e) {{}}
        hideBanner();
        if (window.location.pathname.indexOf('privacidad-y-cookies') !== -1) {{
          window.location.href = '/';
        }}
      }}
      window.openCookieBanner = showBanner;
      try {{
        var saved = localStorage.getItem(KEY);
        if (!saved) {{ showBanner(); }}
      }} catch (e) {{}}
      var btnAccept = document.getElementById('qph-cookie-accept');
      var btnReject = document.getElementById('qph-cookie-reject');
      var btnClose = document.getElementById('qph-cookie-close');
      if (btnAccept) {{
        btnAccept.addEventListener('click', function() {{ handleChoice('accepted'); }});
      }}
      if (btnReject) {{
        btnReject.addEventListener('click', function() {{ handleChoice('necessary'); }});
      }}
      if (btnClose) {{
        btnClose.addEventListener('click', function() {{ handleChoice('necessary'); }});
      }}
    }})();
  </script>
  <script>
    (function() {{
      // Copitos de nieve suaves en Modo Navidad — se desactiva automáticamente tras el 6 de enero de 2027 (23:59 CET)
      if (new Date() > new Date('2027-01-06T23:59:59+01:00')) return;
      if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
      var canvas = document.createElement('canvas');
      canvas.id = 'qph-snow-canvas';
      canvas.setAttribute('aria-hidden', 'true');
      canvas.style.cssText = 'position:fixed;top:0;left:0;width:100vw;height:100vh;pointer-events:none;z-index:9998;';
      document.body.appendChild(canvas);
      var ctx = canvas.getContext('2d');
      if (!ctx) return;
      var w = 0, h = 0, flakes = [];
      function init() {{
        w = canvas.width = window.innerWidth;
        h = canvas.height = window.innerHeight;
        var count = w < 640 ? 28 : 52;
        if (!flakes.length) {{
          for (var i = 0; i < count; i++) {{
            flakes.push({{
              x: Math.random() * w,
              y: Math.random() * h,
              r: 1.5 + Math.random() * 2.5,
              vy: 0.35 + Math.random() * 0.7,
              vx: (Math.random() - 0.5) * 0.3,
              phase: Math.random() * Math.PI * 2,
              alpha: 0.42 + Math.random() * 0.45
            }});
          }}
        }}
      }}
      window.addEventListener('resize', init, {{ passive: true }});
      init();
      function draw() {{
        if (!document.hidden) {{
          ctx.clearRect(0, 0, w, h);
          for (var i = 0; i < flakes.length; i++) {{
            var f = flakes[i];
            f.y += f.vy;
            f.phase += 0.015;
            f.x += Math.sin(f.phase) * 0.35 + f.vx;
            if (f.y > h + 6) {{ f.y = -6; f.x = Math.random() * w; }}
            if (f.x > w + 6) f.x = -6;
            if (f.x < -6) f.x = w + 6;
            ctx.beginPath();
            ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
            ctx.fillStyle = 'rgba(215, 232, 250, ' + f.alpha + ')';
            ctx.shadowColor = 'rgba(15, 23, 42, 0.16)';
            ctx.shadowBlur = 2;
            ctx.fill();
          }}
        }}
        window.requestAnimationFrame(draw);
      }}
      window.requestAnimationFrame(draw);
    }})();
  </script>"""


def strip_markdown(text: str) -> str:
  """Elimina marcas Markdown (**negrita**, *cursiva* y [enlaces](url)) para metadatos y Schema.org."""
  if not text:
    return ""
  s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", text)
  s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
  s = re.sub(r"\*(.+?)\*", r"\1", s)
  return s


def format_inline_html(text: str) -> str:
  """Escapa HTML y convierte **negrita**, *cursiva* y enlaces internos [texto](/ruta/)."""
  if not text:
    return ""
  escaped = html.escape(text)
  escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
  escaped = re.sub(r"\*(.+?)\*", r"<em>\1</em>", escaped)

  def _replace_internal_link(match):
    label, href = match.group(1), match.group(2)
    if href.startswith("/") or href.startswith(SITE_URL):
      return (
          f'<a href="{href}" style="color:var(--terracotta);font-weight:600;'
          f'text-decoration:underline;text-underline-offset:3px;">{label}</a>'
      )
    return label

  escaped = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", _replace_internal_link, escaped)
  return escaped


def format_short_price_badge(price_text: str) -> str:
  """Devuelve una versión corta (<=16 caracteres) del precio para la pastilla sobre la foto."""
  s = price_text.strip()
  s = re.sub(r"\s*\([^)]*\)", "", s).strip()
  if "/" in s:
    if "gratis" in s.lower():
      nums = re.findall(r"\d+(?:,\d+)?\s*€", price_text)
      if nums:
        return f"Gratis – {nums[-1]}"
      return "100% Gratis"
    parts = [p.strip() for p in s.split("/") if p.strip()]
    s = parts[0]
  if s.lower() in (
      "gratis",
      "100% gratis",
      "ruta exterior gratis",
      "ruta por libre gratis",
      "entrada 100% gratis",
  ):
    return "100% Gratis"
  if s.lower() == "ruta libre":
    return "Ruta Gratis"
  if s.lower() == "1,50 € bus":
    return "Desde 1,50 €"
  if "gratis miércoles y domingos" in s.lower():
    return "Gratis / 2,23 €"
  return s


def render_article_card(
    art: dict,
    root_prefix: str,
    is_lead: bool = False,
    initial_hidden: bool = False,
) -> str:
  city_slug = CITIES.get(art["city"], {"slug": art["city"].lower()})["slug"]
  article_href = f"{root_prefix}{city_slug}/{art['slug']}/"
  img_src = f"{root_prefix}{art['image'].lstrip('/')}?v=20261217a"
  img_alt = art.get("imageAlt", art["title"])
  cat_label = art["category"]
  if art.get("weekendDates"):
    cat_label = f"{cat_label} · {art['weekendDates']}"
  lead_cls = " lead-card" if is_lead else ""
  style_attr = ' style="display: none;"' if initial_hidden else ""
  read_cta = "Leer guía →"
  price_text = format_short_price_badge(art.get("priceRange", ""))
  is_freeish = "gratis" in price_text.lower() or "libre" in price_text.lower()
  price_cls = "card-price-tag free-tone" if is_freeish else "card-price-tag"
  return f"""
  <article class="article-card{lead_cls}"{style_attr} data-city="{html.escape(art['city'])}" data-category="{html.escape(art['category'])}" data-search="{html.escape((art['title'] + ' ' + art['excerpt'] + ' ' + ' '.join(art.get('neighborhoods', []))).lower())}">
    <a href="{article_href}" style="text-decoration: none; color: inherit; display: flex; flex-direction: column; height: 100%;">
      <div class="card-image-wrap">
        <img src="{img_src}" alt="{html.escape(img_alt)}" class="card-image" loading="lazy" width="640" height="360" />
        <div class="card-badges-row">
          <span class="card-city-tag"><span class="lead-badge-prefix">⭐ Plan Destacado · </span>{html.escape(art['city'])}</span>
          <span class="{price_cls}">{html.escape(price_text)}</span>
        </div>
      </div>
      <div class="card-body">
        <div class="card-meta-top">
          <span class="card-category">{html.escape(cat_label)}</span>
        </div>
        <h2 class="card-title">{html.escape(strip_markdown(art['title']))}</h2>
        <p class="card-excerpt">{format_inline_html(art['excerpt'])}</p>
        <div class="card-footer">
          <span class="card-neighborhoods">📍 {html.escape(' · '.join(art.get('neighborhoods', [])))}</span>
          <span class="card-read-link">{read_cta}</span>
        </div>
      </div>
    </a>
  </article>"""


def render_filter_script(active_city: str = "all") -> str:
  return f"""
  <script>
    document.addEventListener('DOMContentLoaded', () => {{
      const pageCityMode = {json.dumps(active_city)};
      const CITY_STORAGE_KEY = 'qph_preferred_city';
      const pills = document.querySelectorAll('.style-pill-btn');
      const cityPickCards = document.querySelectorAll('.city-pick-card');
      const searchInput = document.getElementById('article-search-input');
      const cards = document.querySelectorAll('.article-card');
      const heroKicker = document.getElementById('main-hero-kicker');
      const heroHeading = document.getElementById('main-hero-heading');
      const heroSubtitle = document.getElementById('main-hero-subtitle');
      const hubDirectLink = document.getElementById('city-hub-direct-link');
      const mapBannerTitle = document.getElementById('map-banner-title');
      const mapBannerLink = document.getElementById('map-banner-link');

      let currentCat = 'all';
      let currentQuery = '';
      let currentCity = pageCityMode === 'all' ? 'Madrid' : pageCityMode;

      if (pageCityMode !== 'all') {{
        try {{ localStorage.setItem(CITY_STORAGE_KEY, pageCityMode); }} catch (e) {{}}
      }} else {{
        try {{
          const params = new URLSearchParams(window.location.search);
          const urlCity = params.get('ciudad');
          const savedCity = localStorage.getItem(CITY_STORAGE_KEY);
          if (urlCity && document.querySelector(`.city-pick-card[data-city="${{urlCity}}"]`)) {{
            currentCity = urlCity;
          }} else if (savedCity && document.querySelector(`.city-pick-card[data-city="${{savedCity}}"]`)) {{
            currentCity = savedCity;
          }}
        }} catch (e) {{}}
      }}

      function updateCityContext(cityBtn) {{
        if (!cityBtn) return;
        const cName = cityBtn.getAttribute('data-city');
        const cSlug = cityBtn.getAttribute('data-slug');
        const cH1 = cityBtn.getAttribute('data-h1');
        const cIntro = cityBtn.getAttribute('data-intro');
        const cKicker = cityBtn.getAttribute('data-kicker');

        cityPickCards.forEach(b => b.classList.toggle('active', b === cityBtn));
        if (heroKicker && cKicker) heroKicker.textContent = cKicker;
        if (heroHeading && cH1) heroHeading.textContent = cH1;
        if (heroSubtitle && cIntro) heroSubtitle.textContent = cIntro;
        if (hubDirectLink && cSlug) {{
          hubDirectLink.href = cSlug + '/';
          hubDirectLink.textContent = 'Ver guía completa de ' + cName + ' →';
        }}
        if (mapBannerTitle) {{
          mapBannerTitle.textContent = 'Explora todos los planes de ' + cName + ' en el mapa con enlace directo a Google Maps';
        }}
        if (mapBannerLink) {{
          mapBannerLink.href = 'mapa/?ciudad=' + encodeURIComponent(cName);
        }}
      }}

      const emptyState = document.getElementById('empty-filter-state');
      const resetFiltersBtn = document.getElementById('reset-filters-btn');

      function applyFilters() {{
        let firstVisible = true;
        let visibleCount = 0;
        cards.forEach(card => {{
          const cardCity = card.getAttribute('data-city');
          const cat = card.getAttribute('data-category');
          const text = card.getAttribute('data-search') || '';
          const matchCity = pageCityMode !== 'all' || cardCity === currentCity;
          const matchCat = currentCat === 'all' || cat === currentCat;
          const matchQuery = !currentQuery || text.includes(currentQuery);
          if (matchCity && matchCat && matchQuery) {{
            card.style.display = 'flex';
            visibleCount++;
            if (firstVisible && currentCat === 'all' && !currentQuery) {{
              card.classList.add('lead-card');
            }} else {{
              card.classList.remove('lead-card');
            }}
            firstVisible = false;
          }} else {{
            card.style.display = 'none';
            card.classList.remove('lead-card');
          }}
        }});
        if (emptyState) {{
          emptyState.style.display = visibleCount === 0 ? 'block' : 'none';
        }}
      }}

      if (resetFiltersBtn) {{
        resetFiltersBtn.addEventListener('click', () => {{
          currentCat = 'all';
          currentQuery = '';
          if (searchInput) searchInput.value = '';
          pills.forEach(b => b.classList.toggle('active', b.getAttribute('data-category') === 'all'));
          applyFilters();
        }});
      }}

      if (pageCityMode === 'all' && cityPickCards.length > 0) {{
        const initialBtn = document.querySelector(`.city-pick-card[data-city="${{currentCity}}"]`) || cityPickCards[0];
        if (initialBtn) {{
          currentCity = initialBtn.getAttribute('data-city');
          updateCityContext(initialBtn);
          applyFilters();
        }}
        cityPickCards.forEach(btn => {{
          btn.addEventListener('click', () => {{
            currentCity = btn.getAttribute('data-city');
            try {{ localStorage.setItem(CITY_STORAGE_KEY, currentCity); }} catch (e) {{}}
            updateCityContext(btn);
            applyFilters();
          }});
        }});
      }}

      pills.forEach(btn => {{
        btn.addEventListener('click', () => {{
          pills.forEach(b => b.classList.remove('active'));
          btn.classList.add('active');
          currentCat = btn.getAttribute('data-category');
          applyFilters();
        }});
      }});

      if (searchInput) {{
        searchInput.addEventListener('input', e => {{
          currentQuery = e.target.value.trim().toLowerCase();
          applyFilters();
        }});
      }}
    }});
  </script>"""


def build_listing_page(
    articles: list,
    output_path: str,
    title: str,
    description: str,
    canonical_url: str,
    h1: str,
    subtitle: str,
    kicker: str,
    root_prefix: str,
    active_city: str,
):
  cards_html_list = []
  seen_lead = False
  for a in articles:
    if active_city == "all":
      is_visible_default = a["city"] == "Madrid"
      is_lead = is_visible_default and not seen_lead
      if is_lead:
        seen_lead = True
      cards_html_list.append(
          render_article_card(
              a,
              root_prefix,
              is_lead=is_lead,
              initial_hidden=False,
          )
      )
    else:
      is_lead = not seen_lead and len(articles) > 1
      if is_lead:
        seen_lead = True
      cards_html_list.append(
          render_article_card(
              a, root_prefix, is_lead=is_lead, initial_hidden=False
          )
      )
  cards_html = "\n".join(cards_html_list)

  city_label = active_city if active_city != "all" else "Madrid"
  seo_city_label = (
      active_city
      if active_city != "all"
      else "Madrid, Barcelona, Valencia, Sevilla y Toledo"
  )
  guide_links = []
  for a in articles:
    c_slug = CITIES.get(a["city"], {"slug": a["city"].lower()})["slug"]
    href = f"{root_prefix}{c_slug}/{a['slug']}/"
    guide_links.append(
        f'<li style="margin-bottom:0.35rem;"><a href="{href}"'
        ' style="color:var(--terracotta);font-weight:600;text-decoration:none;">'
        f"<strong>{html.escape(a['city'])}:</strong> {html.escape(a['title'])}</a> — {html.escape(a['priceRange'])}</li>"
    )

  city_selector_html = ""
  if active_city == "all":
    city_order = ["Madrid", "Toledo", "Barcelona", "Valencia", "Sevilla"]
    city_buttons = []
    for c_name in city_order:
      c_info = CITIES[c_name]
      active_cls = " active" if c_name == "Madrid" else ""
      selector_img = c_info.get("selectorImage", c_info["ogImage"])
      thumb_src = f"{root_prefix}{selector_img.lstrip('/')}"
      city_buttons.append(f"""
          <button
            type="button"
            class="city-pick-card{active_cls}"
            data-city="{html.escape(c_name)}"
            data-slug="{html.escape(c_info['slug'])}"
            data-h1="{html.escape(c_info['h1'])}"
            data-intro="{html.escape(c_info['intro'])}"
            data-kicker="GUÍA DE {html.escape(c_name.upper())} · ACTUALIZADA CADA SEMANA"
          >
            <img src="{thumb_src}" alt="Planes en {html.escape(c_name)}" class="city-pick-photo" loading="eager" width="320" height="180" />
            <span class="city-pick-overlay"></span>
            <span class="city-pick-badge">Activa</span>
            <span class="city-pick-meta">
              <span class="city-pick-name">{html.escape(c_name)}</span>
            </span>
          </button>""")
    city_selector_html = f"""
      <div class="city-selector-showcase" aria-label="Selector de ciudad">
        <div class="city-selector-header">
          <span class="city-selector-title">📍 Elige tu ciudad para explorar planes</span>
          <a href="madrid/" id="city-hub-direct-link" class="city-selector-hub-link">Ver guía completa de Madrid →</a>
        </div>
        <div class="city-selector-grid">
          {''.join(city_buttons)}
        </div>
      </div>"""

  map_href = (
      f"{root_prefix}mapa/?ciudad={urllib.parse.quote(city_label)}"
  )
  map_banner = f"""
    <div class="editorial-map-banner">
      <div class="editorial-map-banner-left">
        <div class="editorial-map-banner-icon" aria-hidden="true">🗺️</div>
        <div>
          <span class="editorial-map-banner-kicker">MAPA INTERACTIVO CON REDIRECCIÓN A GOOGLE MAPS</span>
          <div id="map-banner-title" class="editorial-map-banner-title">
            Explora todos los planes de {html.escape(city_label)} en el mapa con enlace directo a Google Maps
          </div>
        </div>
      </div>
      <a id="map-banner-link" href="{map_href}" class="editorial-map-banner-cta">
        Abrir Mapa de Planes →
      </a>
    </div>"""

  city_info = CITIES.get(active_city, {})
  city_seo_text = city_info.get(
      "seoText",
      "Seleccionamos planes originales, rutas explicadas paso a paso con"
      " horarios y paradas de transporte público, programas oficiales de"
      " fiestas y puentes, jardines secretos gratuitos y citas en pareja en"
      " Madrid, Barcelona, Valencia, Sevilla y Toledo.",
  )
  city_neighborhoods = city_info.get(
      "neighborhoods",
      ["Madrid", "Toledo", "Barcelona", "Valencia", "Sevilla"],
  )
  neighborhood_pills = "".join(
      f'<span style="background:var(--bg-sand);border:1px solid var(--border-subtle);padding:0.3rem 0.7rem;border-radius:var(--radius-pill);font-size:0.8rem;font-weight:600;color:var(--ink-secondary);">{html.escape(nb)}</span>'
      for nb in city_neighborhoods
  )

  city_faqs = city_info.get("faqs", [])
  city_faqs_html = ""
  if city_faqs:
    faq_cards = "".join(
        f"""
        <div style="background: var(--bg-elevated); border: 1px solid var(--border-hairline); border-radius: var(--radius-sm); padding: 1.05rem 1.25rem; margin-bottom: 0.75rem;">
          <h3 style="font-size: 0.98rem; font-weight: 700; color: var(--ink-primary); margin-bottom: 0.35rem;">{html.escape(f['question'])}</h3>
          <p style="font-size: 0.92rem; color: var(--ink-secondary); line-height: 1.65; margin: 0;">{html.escape(f['answer'])}</p>
        </div>"""
        for f in city_faqs
    )
    city_faqs_html = f"""
      <div style="margin-top: 2rem;">
        <h2 style="font-family: var(--font-serif); font-size: 1.3rem; color: var(--ink-primary); margin-bottom: 0.85rem;">
          Preguntas frecuentes sobre planes en {html.escape(seo_city_label)}
        </h2>
        {faq_cards}
      </div>"""

  seo_bottom_section = f"""
    <section style="margin-top: 3.5rem; padding-top: 2rem; border-top: 1px solid var(--border-hairline); max-width: 820px; color: var(--ink-secondary); font-size: 0.95rem;">
      <h2 style="font-family: var(--font-serif); font-size: 1.4rem; color: var(--ink-primary); margin-bottom: 0.65rem;">
        ¿Qué plan hacer en {html.escape(seo_city_label)} hoy y este fin de semana?
      </h2>
      <p style="margin-bottom: 0.85rem; line-height: 1.72;">
        {html.escape(city_seo_text)}
      </p>
      <div style="display:flex;flex-wrap:wrap;gap:0.45rem;margin-bottom:1.15rem;">
        {neighborhood_pills}
      </div>
      <p style="margin-bottom: 0.65rem; font-weight: 600; color: var(--ink-primary);">
        Índice completo de guías verificadas en {html.escape(seo_city_label)}:
      </p>
      <ul style="margin-left: 1.25rem; line-height: 1.75;">
        {''.join(guide_links)}
      </ul>
      {city_faqs_html}
    </section>"""

  og_img_rel = city_info.get(
      "ogImage", "images/planes-este-fin-de-semana-madrid-feria-barroca.jpg"
  )
  full_og_img = f"{SITE_URL}/{og_img_rel.lstrip('/')}"

  schema_ld = [
      {
          "@context": "https://schema.org",
          "@type": "CollectionPage",
          "name": title,
          "description": description,
          "url": canonical_url,
          "inLanguage": "es-ES",
          "image": full_og_img,
      },
      {
          "@context": "https://schema.org",
          "@type": "ItemList",
          "name": h1,
          "numberOfItems": len(articles),
          "itemListElement": [
              {
                  "@type": "ListItem",
                  "position": idx,
                  "name": a["title"],
                  "url": (
                      f"{SITE_URL}/{CITIES.get(a['city'], {'slug': a['city'].lower()})['slug']}/{a['slug']}/"
                  ),
              }
              for idx, a in enumerate(articles, start=1)
          ],
      },
  ]

  if active_city == "all":
    schema_ld.append({
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": "Qué Plan Hoy",
        "alternateName": "¿Qué Plan Hoy?",
        "url": f"{SITE_URL}/",
        "inLanguage": "es-ES",
        "publisher": {
            "@type": "Organization",
            "name": "Qué Plan Hoy",
            "url": f"{SITE_URL}/",
            "logo": {
                "@type": "ImageObject",
                "url": f"{SITE_URL}/favicon-512x512.png",
                "width": 512,
                "height": 512,
            },
        },
    })
    schema_ld.append({
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "Qué Plan Hoy",
        "alternateName": "¿Qué Plan Hoy?",
        "url": f"{SITE_URL}/",
        "logo": f"{SITE_URL}/favicon-512x512.png",
    })
  else:
    schema_ld.append({
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": 1,
                "name": "Inicio",
                "item": f"{SITE_URL}/",
            },
            {
                "@type": "ListItem",
                "position": 2,
                "name": f"Planes en {active_city}",
                "item": canonical_url,
            },
        ],
    })
    if city_faqs:
      schema_ld.append({
          "@context": "https://schema.org",
          "@type": "FAQPage",
          "mainEntity": [
              {
                  "@type": "Question",
                  "name": f["question"],
                  "acceptedAnswer": {"@type": "Answer", "text": f["answer"]},
              }
              for f in city_faqs
          ],
      })

  initial_kicker = (
      "GUÍA DE MADRID · ACTUALIZADA CADA SEMANA" if active_city == "all" else kicker
  )
  initial_h1 = CITIES["Madrid"]["h1"] if active_city == "all" else h1
  initial_subtitle = (
      CITIES["Madrid"]["intro"] if active_city == "all" else subtitle
  )

  page_html = f"""{render_head(title, description, canonical_url, root_prefix, schema_ld, og_image=full_og_img)}
<body>
  {render_header(root_prefix, active_city)}

  <main class="main-container">
    <section class="page-header-section" aria-labelledby="main-hero-heading">
      {city_selector_html}
      <div class="hero-header-row">
        <div class="hero-header-copy">
          <span class="hero-kicker" id="main-hero-kicker">{html.escape(initial_kicker)}</span>
          <h1 class="hero-title" id="main-hero-heading">{html.escape(initial_h1)}</h1>
          <p class="hero-subtitle" id="main-hero-subtitle">{html.escape(initial_subtitle)}</p>
        </div>
        <div class="search-box-wrapper">
          <input
            type="search"
            id="article-search-input"
            class="search-input"
            placeholder="🔍 Buscar plan o barrio..."
            aria-label="Buscar planes"
          />
        </div>
      </div>

      <div class="filter-toolbar" aria-label="Filtrar por tipo de plan">
        <div class="style-pills">
          <button type="button" class="style-pill-btn active" data-category="all" id="filter-cat-all">Todos</button>
          <button type="button" class="style-pill-btn" data-category="Este Fin de Semana" id="filter-cat-weekend">📅 Este fin de semana</button>
          <button type="button" class="style-pill-btn" data-category="Gratis y Baratos" id="filter-cat-cheap">💸 Gratis y baratos</button>
          <button type="button" class="style-pill-btn" data-category="Planes Diferentes" id="filter-cat-unique">✨ Planes diferentes</button>
          <button type="button" class="style-pill-btn" data-category="En Pareja" id="filter-cat-couple">❤️ En pareja</button>
        </div>
      </div>
    </section>

    <section aria-label="Guías de planes">
      <div class="articles-grid" id="articles-grid-container">
        {cards_html}
      </div>
      <div id="empty-filter-state" class="empty-filter-state" role="status" aria-live="polite">
        <p style="font-family: var(--font-serif); font-size: 1.25rem; font-weight: 700; color: var(--ink-primary); margin-bottom: 0.4rem;">
          No hemos encontrado planes con ese filtro en esta ciudad
        </p>
        <p style="font-size: 0.92rem; color: var(--ink-secondary); margin-bottom: 1rem;">
          Prueba con otra palabra clave o vuelve a ver todas las guías disponibles.
        </p>
        <button type="button" id="reset-filters-btn" style="background: var(--terracotta); color: #fff; border: none; padding: 0.6rem 1.2rem; border-radius: var(--radius-pill); font-weight: 700; font-size: 0.86rem; cursor: pointer;">
          Ver todos los planes →
        </button>
      </div>
    </section>

    {map_banner}

    {seo_bottom_section}
  </main>

  {render_footer(root_prefix)}
  {render_filter_script(active_city)}
</body>
</html>
"""
  os.makedirs(os.path.dirname(output_path), exist_ok=True)
  with open(output_path, "w", encoding="utf-8") as f:
    f.write(page_html)


def build_article_page(art: dict, all_articles: list):
  city_name = art["city"]
  city_info = CITIES.get(
      city_name,
      {
          "slug": city_name.lower(),
          "lat": 40.4168,
          "lng": -3.7038,
          "h1": f"Planes en {city_name}",
      },
  )
  city_slug = city_info["slug"]
  root_prefix = "../../"
  output_path = os.path.join(
      PUBLIC_DIR, city_slug, art["slug"], "index.html"
  )
  canonical_url = f"{SITE_URL}/{city_slug}/{art['slug']}/"
  img_src = f"{root_prefix}{art['image'].lstrip('/')}?v=20261217a"
  img_alt = art.get("imageAlt", art["title"])
  img_credit = art.get("imageCredit", "").strip()
  hero_caption = (
      f"{html.escape(img_alt)} · <strong style='color:var(--ink-secondary);'>{html.escape(img_credit)}</strong>"
      if img_credit
      else html.escape(img_alt)
  )
  full_img_url = f"{SITE_URL}/{art['image'].lstrip('/')}"
  is_single_plan = art.get("articleType") == "single_plan"
  mod_iso = art.get("modifiedAt") or art["publishedAt"]

  article_schema = {
      "@context": "https://schema.org",
      "@type": "Article",
      "mainEntityOfPage": {
          "@type": "WebPage",
          "@id": canonical_url,
      },
      "headline": art["title"],
      "description": art["metaDescription"],
      "image": [full_img_url],
      "inLanguage": "es-ES",
      "datePublished": art["publishedAt"],
      "dateModified": mod_iso,
      "about": {
          "@type": "City",
          "name": city_name,
      },
      "keywords": ", ".join(
          [f"planes en {city_name}", art["category"]]
          + art.get("neighborhoods", [])
      ),
      "author": {
          "@type": "Organization",
          "name": "Qué Plan Hoy",
          "url": f"{SITE_URL}/sobre-nosotros/",
      },
      "publisher": {
          "@type": "Organization",
          "name": "Qué Plan Hoy",
          "url": SITE_URL,
          "logo": {
              "@type": "ImageObject",
              "url": f"{SITE_URL}/favicon-512x512.png",
              "width": 512,
              "height": 512,
          },
      },
  }
  itemlist_schema = {
      "@context": "https://schema.org",
      "@type": "ItemList",
      "name": art["title"],
      "description": art["metaDescription"],
      "numberOfItems": len(art.get("sections", [])),
      "itemListElement": [
          {
              "@type": "ListItem",
              "position": idx,
              "name": strip_markdown(sec.get("venue", sec["heading"])),
              "description": strip_markdown(sec["content"].replace("\n\n", " ")),
              "url": f"{canonical_url}#plan-{idx}",
          }
          for idx, sec in enumerate(art.get("sections", []), start=1)
      ],
  }
  raw_faqs = art.get("faqs") or art.get("faq") or []
  normalized_faqs = [
      {
          "question": f.get("question") or f.get("q", ""),
          "answer": f.get("answer") or f.get("a", ""),
      }
      for f in raw_faqs
      if (f.get("question") or f.get("q")) and (f.get("answer") or f.get("a"))
  ]
  faq_schema = {
      "@context": "https://schema.org",
      "@type": "FAQPage",
      "mainEntity": [
          {
              "@type": "Question",
              "name": strip_markdown(f["question"]),
              "acceptedAnswer": {"@type": "Answer", "text": strip_markdown(f["answer"])},
          }
          for f in normalized_faqs
      ],
  }
  breadcrumb_schema = {
      "@context": "https://schema.org",
      "@type": "BreadcrumbList",
      "itemListElement": [
          {
              "@type": "ListItem",
              "position": 1,
              "name": "Inicio",
              "item": f"{SITE_URL}/",
          },
          {
              "@type": "ListItem",
              "position": 2,
              "name": f"Planes en {city_name}",
              "item": f"{SITE_URL}/{city_slug}/",
          },
          {
              "@type": "ListItem",
              "position": 3,
              "name": art["title"],
              "item": canonical_url,
          },
      ],
  }

  toc_items = []
  article_pins = []
  for idx, sec in enumerate(art.get("sections", []), start=1):
    venue_label = sec.get("venue", sec["heading"])
    toc_prefix = f"Paso {idx}: " if is_single_plan else f"{idx}. "
    toc_items.append(
        f'<li><a href="#plan-{idx}">{toc_prefix}{html.escape(venue_label)}</a></li>'
    )
    maps_query = urllib.parse.quote(f"{venue_label}, {city_name}, España")
    maps_url = f"https://www.google.com/maps/search/?api=1&query={maps_query}"
    article_pins.append({
        "idx": idx,
        "name": venue_label,
        "location": sec.get("location", ""),
        "price": sec.get("price", ""),
        "lat": sec.get("lat", city_info.get("lat", 40.4168)),
        "lng": sec.get("lng", city_info.get("lng", -3.7038)),
        "image": (
            f"{root_prefix}{sec['image'].lstrip('/')}?v=20261217a"
            if sec.get("image")
            else img_src
        ),
        "mapsUrl": maps_url,
        "anchor": f"#plan-{idx}",
    })

  wa_text = urllib.parse.quote(
      f"Mira este plan en {city_name}: {art['title']} {canonical_url}"
  )
  wa_share_url = f"https://api.whatsapp.com/send?text={wa_text}"

  toc_heading = (
      "Guía paso a paso de este plan"
      if is_single_plan
      else "En este artículo"
  )
  toc_html = (
      ""
      if len(toc_items) <= 1
      else f"""
    <nav class="article-toc" aria-label="Índice del artículo">
      <div class="article-toc-header">
        <span class="article-toc-title">{toc_heading}</span>
        <a href="{wa_share_url}" target="_blank" rel="noopener" style="font-size: 0.78rem; font-weight: 600; color: var(--olive); text-decoration: none;">
          Enviar por WhatsApp ↗
        </a>
      </div>
      <ol class="article-toc-list">
        {''.join(toc_items)}
      </ol>
    </nav>"""
  )


  is_full_guide = art.get("layout") == "full_guide"
  route_map = art.get("routeMap")

  if route_map and route_map.get("stops"):
    stops = route_map["stops"]
    route_coords = route_map.get("routeCoords") or [[s["lat"], s["lng"]] for s in stops]
    route_color = route_map.get("color", "#b91c1c")
    route_title = route_map.get("title", f"🗺️ Mapa interactivo del recorrido en {city_name}")
    route_subtitle = route_map.get("subtitle", "Toca cualquier número para ver la hora aproximada de paso y consejos.")
    stops_json = json.dumps(stops, ensure_ascii=False)
    coords_json = json.dumps(route_coords, ensure_ascii=False)
    stop_chips = []
    for s_idx, st in enumerate(stops, start=1):
      badge_bg = "#15803d" if s_idx == 1 else ("#1d4ed8" if s_idx == len(stops) else "#c84b31")
      t_str = f" · {html.escape(st['time'])}" if st.get("time") else ""
      stop_chips.append(
          f'<span style="display:inline-flex;align-items:center;gap:0.35rem;background:#fff;border:1px solid var(--border-hairline);border-radius:999px;padding:0.28rem 0.68rem;font-size:0.79rem;color:var(--ink-primary);">'
          f'<strong style="display:inline-flex;align-items:center;justify-content:center;width:19px;height:19px;border-radius:50%;background:{badge_bg};color:#fff;font-size:0.7rem;">{s_idx}</strong>'
          f'<span>{html.escape(st["name"])}<span style="color:var(--ink-muted);">{t_str}</span></span></span>'
      )
    article_map_html = f"""
    <section style="margin: 1.75rem 0 2.25rem; background: var(--bg-sand); border: 1px solid var(--border-subtle); border-radius: var(--radius-md); overflow: hidden;" aria-label="Mapa interactivo del recorrido">
      <div style="padding: 0.95rem 1.2rem; border-bottom: 1px solid var(--border-hairline);">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem;">
          <span style="font-size: 0.95rem; font-weight: 700; color: var(--ink-primary);">{html.escape(route_title)}</span>
          <span style="font-size: 0.76rem; font-weight: 600; color: var(--ink-muted);">🟢 Salida · 🔴 Recorrido · 🔵 Llegada</span>
        </div>
        <p style="font-size: 0.83rem; color: var(--ink-secondary); margin: 0.3rem 0 0;">{html.escape(route_subtitle)}</p>
      </div>
      <div id="article-leaflet-map" style="width: 100%; height: 430px; z-index: 1;"></div>
      <div style="padding: 0.85rem 1.1rem; border-top: 1px solid var(--border-hairline); display: flex; flex-wrap: wrap; gap: 0.45rem; background: #faf8f5;">
        {''.join(stop_chips)}
      </div>
    </section>
    <script>
      document.addEventListener('DOMContentLoaded', function() {{
        var stops = {stops_json};
        var routeCoords = {coords_json};
        if (!stops.length || typeof L === 'undefined') return;
        var map = L.map('article-leaflet-map', {{ scrollWheelZoom: false }});
        L.tileLayer('https://{{s}}.tile.openstreetmap.fr/hot/{{z}}/{{x}}/{{y}}.png', {{
          attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
          maxZoom: 19
        }}).addTo(map);
        var line = L.polyline(routeCoords, {{
          color: {json.dumps(route_color)},
          weight: 5,
          opacity: 0.88,
          lineJoin: 'round'
        }}).addTo(map);
        L.polyline(routeCoords, {{
          color: '#ffffff',
          weight: 2,
          opacity: 0.55,
          dashArray: '6, 8'
        }}).addTo(map);
        stops.forEach(function(s, i) {{
          var num = i + 1;
          var bg = (num === 1) ? '#15803d' : (num === stops.length ? '#1d4ed8' : '#c84b31');
          var icon = L.divIcon({{
            className: 'custom-num-pin',
            html: '<div style="background:' + bg + ';color:#fff;width:30px;height:30px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:13px;border:2.5px solid #fff;box-shadow:0 2px 8px rgba(0,0,0,0.35);">' + num + '</div>',
            iconSize: [30, 30],
            iconAnchor: [15, 15],
            popupAnchor: [0, -14]
          }});
          var mapsUrl = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(s.lat + ',' + s.lng);
          var popupHtml = '<div style="width:235px;font-family:Plus Jakarta Sans,sans-serif;">' +
            '<div style="font-weight:800;font-size:13.5px;color:#1c1917;margin-bottom:3px;">' + num + '. ' + s.name + '</div>' +
            (s.time ? '<div style="font-size:12px;font-weight:700;color:' + bg + ';margin-bottom:5px;">🕕 ' + s.time + '</div>' : '') +
            (s.note ? '<div style="font-size:12px;color:#44403c;line-height:1.4;margin-bottom:8px;">' + s.note + '</div>' : '') +
            '<a href="' + mapsUrl + '" target="_blank" rel="noopener" style="display:block;text-align:center;background:#1c1917;color:#fff;text-decoration:none;font-weight:600;font-size:11.5px;padding:6px 10px;border-radius:6px;">📍 Abrir punto en Google Maps ↗</a>' +
          '</div>';
          L.marker([s.lat, s.lng], {{ icon: icon }}).addTo(map).bindPopup(popupHtml);
        }});
        map.fitBounds(line.getBounds(), {{ padding: [36, 36], maxZoom: 15 }});
      }});
    </script>"""
  else:
    map_title = (
        "🗺️ Mapa interactivo del recorrido"
        if is_single_plan
        else f"🗺️ Mapa con las ubicaciones en {html.escape(city_name)}"
    )
    pins_json = json.dumps(article_pins, ensure_ascii=False)
    article_map_html = f"""
    <section style="margin: 1.75rem 0 2.25rem; background: var(--bg-sand); border: 1px solid var(--border-subtle); border-radius: var(--radius-md); overflow: hidden;" aria-label="Mapa de ubicaciones del artículo">
      <div style="padding: 0.85rem 1.15rem; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem; border-bottom: 1px solid var(--border-hairline);">
        <span style="font-size: 0.88rem; font-weight: 700; color: var(--ink-primary);">{map_title}</span>
        <a href="{root_prefix}mapa/?ciudad={urllib.parse.quote(city_name)}" style="font-size: 0.78rem; font-weight: 600; color: var(--terracotta); text-decoration: none;">
          Ver todos los planes de {html.escape(city_name)} en el gran mapa →
        </a>
      </div>
      <div id="article-leaflet-map" style="width: 100%; height: 340px; z-index: 1;"></div>
    </section>
    <script>
      document.addEventListener('DOMContentLoaded', function() {{
        var pins = {pins_json};
        if (!pins.length || typeof L === 'undefined') return;
        var map = L.map('article-leaflet-map', {{ scrollWheelZoom: false }});
        L.tileLayer('https://{{s}}.tile.openstreetmap.fr/hot/{{z}}/{{x}}/{{y}}.png', {{
          attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors, Tiles style by <a href="https://www.hotosm.org/" target="_blank">HOT</a>',
          maxZoom: 19
        }}).addTo(map);
        var bounds = [];
        pins.forEach(function(p) {{
          bounds.push([p.lat, p.lng]);
          var icon = L.divIcon({{
            className: 'custom-num-pin',
            html: '<div style="background:#c84b31;color:#fff;width:30px;height:30px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:13px;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,0.3);">' + p.idx + '</div>',
            iconSize: [30, 30],
            iconAnchor: [15, 15],
            popupAnchor: [0, -14]
          }});
          var popupHtml = '<div style="width:220px;font-family:Plus Jakarta Sans,sans-serif;">' +
            '<img src="' + p.image + '" alt="' + p.name.replace(/"/g, '&quot;') + '" style="width:100%;height:105px;object-fit:cover;border-radius:6px;margin-bottom:6px;display:block;" />' +
            '<div style="font-weight:700;font-size:13px;color:#1c1917;line-height:1.3;margin-bottom:4px;">' + p.idx + '. ' + p.name + '</div>' +
            '<div style="font-size:11.5px;color:#57534e;margin-bottom:8px;">' + p.price + '</div>' +
            '<a href="' + p.mapsUrl + '" target="_blank" rel="noopener" style="display:block;text-align:center;background:#c84b31;color:#fff;text-decoration:none;font-weight:600;font-size:12px;padding:6px 10px;border-radius:6px;">📍 Ver en Google Maps ↗</a>' +
          '</div>';
          L.marker([p.lat, p.lng], {{ icon: icon }}).addTo(map).bindPopup(popupHtml);
        }});
        if (bounds.length === 1) {{
          map.setView(bounds[0], 15);
        }} else {{
          map.fitBounds(bounds, {{ padding: [38, 38], maxZoom: 15 }});
        }}
      }});
    </script>"""

  sections_html = []
  if is_full_guide:
    toc_html = ""
    full_paras = art.get("fullGuideParagraphs", [])
    intro_txt = art.get("intro", "").strip()
    body_parts = []
    if intro_txt:
      body_parts.append(
          f'<p style="font-size: 1.07rem; color: var(--ink-primary); line-height: 1.82; margin-bottom: 1.15rem;">{format_inline_html(intro_txt)}</p>'
      )
    for fp in full_paras:
      fp_s = fp.strip()
      if not fp_s:
        continue
      if fp_s.startswith("### "):
        body_parts.append(
            f'<h3 style="font-family: var(--font-serif); font-size: 1.28rem; color: var(--ink-primary); margin: 1.7rem 0 0.65rem; line-height: 1.28;">{format_inline_html(fp_s[4:])}</h3>'
        )
      elif fp_s.startswith("## "):
        body_parts.append(
            f'<h2 style="font-family: var(--font-serif); font-size: 1.48rem; color: var(--ink-primary); margin: 2rem 0 0.75rem; line-height: 1.25;">{format_inline_html(fp_s[3:])}</h2>'
        )
      elif fp_s.startswith("- "):
        items = [line[2:].strip() for line in fp_s.splitlines() if line.strip().startswith("- ")]
        lis = "".join(f'<li style="margin-bottom: 0.45rem;">{format_inline_html(it)}</li>' for it in items)
        body_parts.append(
            f'<ul style="font-size: 1.03rem; color: var(--ink-primary); line-height: 1.74; margin: 0.5rem 0 1.2rem 1.3rem;">{lis}</ul>'
        )
      else:
        body_parts.append(
            f'<p style="font-size: 1.05rem; color: var(--ink-primary); line-height: 1.82; margin-bottom: 1.08rem;">{format_inline_html(fp_s)}</p>'
        )
    tips_list = art.get("tips", [])
    if tips_list:
      tips_lis = "".join(
          f'<li style="margin-bottom: 0.45rem;">{format_inline_html(t)}</li>' for t in tips_list
      )
      body_parts.append(f"""
        <div style="margin: 1.85rem 0; padding: 1.25rem 1.45rem; background: var(--bg-sand); border-left: 4px solid var(--terracotta); border-radius: var(--radius-sm);">
          <div style="font-weight: 800; font-size: 0.96rem; color: var(--ink-primary); margin-bottom: 0.55rem;">💡 Consejos clave para ir sobre seguro</div>
          <ul style="font-size: 0.97rem; color: var(--ink-secondary); line-height: 1.68; margin: 0 0 0 1.15rem;">{tips_lis}</ul>
        </div>""")
    sections_html.append(f'<div class="full-guide-body" style="margin-top: 0.5rem;">{"".join(body_parts)}</div>')
  else:
    for idx, sec in enumerate(art.get("sections", []), start=1):
      venue_name = sec.get("venue", sec["heading"])
      sec_img = sec.get("image", "")
      sec_alt = sec.get("imageAlt", venue_name)
      sec_credit = sec.get("imageCredit", "").strip()
      sec_caption = (
          f"{html.escape(sec_alt)} · <strong style='color:var(--ink-secondary);'>{html.escape(sec_credit)}</strong>"
          if sec_credit
          else html.escape(sec_alt)
      )
      sec_img_html = ""
      if sec_img:
        sec_img_html = f"""
        <figure style="margin: 1.15rem 0 1.25rem; border-radius: var(--radius-md); overflow: hidden; border: 1px solid var(--border-subtle); background: var(--bg-sand);">
          <img src="{root_prefix}{html.escape(sec_img)}?v=20261217a" alt="{html.escape(sec_alt)}" loading="lazy" width="800" height="450" style="width: 100%; height: auto; max-height: 420px; object-fit: cover; display: block;" />
          <figcaption style="padding: 0.55rem 0.95rem; font-size: 0.8rem; color: var(--ink-muted);">
            {sec_caption}
          </figcaption>
        </figure>"""

      paragraphs = [
          p.strip() for p in sec.get("content", "").split("\n\n") if p.strip()
      ]
      paragraphs_html = "\n        ".join(
          f'<p style="font-size: 1.05rem; color: var(--ink-primary); line-height: 1.78; margin-bottom: 0.95rem;">{format_inline_html(p)}</p>'
          for p in paragraphs
      )

      sections_html.append(f"""
      <section class="reader-section" id="plan-{idx}" style="scroll-margin-top: 90px;">
        <h2>{html.escape(strip_markdown(sec['heading']))}</h2>
        {paragraphs_html}{sec_img_html}
        <div class="venue-meta-bar">
          <span><strong>Dónde:</strong> {format_inline_html(sec['location'])}</span>
          <span><strong>Precio:</strong> {format_inline_html(sec['price'])}</span>
        </div>
      </section>""")


  aff = art.get("affiliate", {})
  aff_url = aff.get(
      "url", f"https://www.civitatis.com/es/{city_slug}/"
  )
  civitatis_aid = os.environ.get("CIVITATIS_AID", "").strip()
  if (
      civitatis_aid
      and "civitatis.com" in aff_url
      and "aid=" not in aff_url
  ):
    sep = "&" if "?" in aff_url else "?"
    aff_url = f"{aff_url}{sep}aid={civitatis_aid}"
  affiliate_html = ""
  if aff:
    affiliate_html = f"""
      <aside class="affiliate-callout" aria-label="Actividad recomendada">
        <div class="affiliate-info">
          <span class="affiliate-badge">{html.escape(aff.get('badge', 'Para completar el plan'))}</span>
          <h3 style="font-family: var(--font-serif); font-size: 1.25rem; margin-bottom: 0.3rem;">
            {html.escape(aff.get('title', ''))}
          </h3>
          <p style="font-size: 0.92rem; color: var(--ink-secondary);">
            {html.escape(aff.get('description', ''))}
          </p>
        </div>
        <div class="affiliate-action">
          <div style="font-weight: 600; font-size: 0.9rem; color: var(--ink-secondary); margin-bottom: 0.45rem;">{html.escape(aff.get('price', ''))}</div>
          <a href="{html.escape(aff_url)}" target="_blank" rel="noopener sponsored" class="affiliate-cta-btn">
            {html.escape(aff.get('ctaText', 'Ver horarios y reservar →'))}
          </a>
        </div>
      </aside>"""

  faqs_html = []
  for faq in normalized_faqs:
    faqs_html.append(f"""
      <div style="background: var(--bg-elevated); border: 1px solid var(--border-hairline); border-radius: var(--radius-sm); padding: 1.15rem 1.35rem; margin-bottom: 0.85rem;">
        <h3 style="font-size: 1rem; font-weight: 700; margin-bottom: 0.35rem;">{format_inline_html(faq['question'])}</h3>
        <p style="font-size: 0.94rem; color: var(--ink-secondary);">{format_inline_html(faq['answer'])}</p>
      </div>""")

  related = [
      a
      for a in all_articles
      if a["id"] != art["id"] and a["city"] == city_name
  ]
  if len(related) < 3:
    related += [
        a
        for a in all_articles
        if a["id"] != art["id"] and a["city"] != city_name
    ][: 3 - len(related)]

  related_cards = "\n".join(
      render_article_card(r, root_prefix, is_lead=False) for r in related[:3]
  )

  cat_header = art["category"]
  if art.get("weekendDates"):
    cat_header = f"{cat_header} · {art['weekendDates']}"

  read_mins = (
      int(str(art.get("readTime", "6")).split()[0])
      if is_full_guide and art.get("readTime")
      else max(3, min(6, len(art.get("sections", []))))
  )
  when_label = (
      art.get("whenLabel")
      or art.get("weekendDates")
      or "Abierto todo el año (ideal hoy o este finde)"
  )
  _month_names_es = {
      "01": "enero", "02": "febrero", "03": "marzo", "04": "abril",
      "05": "mayo", "06": "junio", "07": "julio", "08": "agosto",
      "09": "septiembre", "10": "octubre", "11": "noviembre", "12": "diciembre",
  }
  _pub = str(art.get("publishedAt", "2027-01-01"))
  _parts = _pub.split("-")
  updated_label = (
      f"Actualizado en {_month_names_es.get(_parts[1], 'enero')} de {_parts[0]}"
      if len(_parts) >= 2
      else "Actualizado en enero de 2027"
  )
  zones_label = " · ".join(art.get("neighborhoods", [city_name])[:3])

  quick_summary_html = f"""
      <aside class="quick-summary-box" aria-label="Resumen práctico en 30 segundos">
        <div class="quick-summary-header">
          <span class="quick-summary-title">⚡ En 30 segundos · Datos prácticos</span>
          <a href="#article-leaflet-map" style="font-size: 0.78rem; font-weight: 700; color: var(--terracotta); text-decoration: none;">🗺️ Saltar al mapa interactivo ↓</a>
        </div>
        <div class="quick-summary-grid">
          <div class="quick-summary-item">
            <strong>💶 Presupuesto</strong>
            <span>{html.escape(art['priceRange'])}</span>
          </div>
          <div class="quick-summary-item">
            <strong>🗓️ Cuándo ir</strong>
            <span>{html.escape(when_label)}</span>
          </div>
          <div class="quick-summary-item">
            <strong>📍 Zonas incluidas</strong>
            <span>{html.escape(zones_label)}</span>
          </div>
        </div>
      </aside>"""

  page_html = f"""{render_head(art['metaTitle'], art['metaDescription'], canonical_url, root_prefix, [article_schema, itemlist_schema, faq_schema, breadcrumb_schema], full_img_url, include_leaflet=True, og_type="article")}
<body>
  {render_header(root_prefix, city_name)}

  <main class="main-container" style="max-width: 820px;">
    <nav aria-label="Migas de pan" style="font-size: 0.84rem; color: var(--ink-muted); margin-bottom: 1.25rem;">
      <a href="{root_prefix}" style="color: var(--ink-secondary); text-decoration: none;">Inicio</a>
      <span> / </span>
      <a href="{root_prefix}{city_slug}/" style="color: var(--ink-secondary); text-decoration: none;">Planes en {html.escape(city_name)}</a>
      <span> / </span>
      <span style="color: var(--ink-primary);">{html.escape(art['category'])}</span>
    </nav>

    <article>
      <div style="display: flex; gap: 0.5rem; align-items: center; font-size: 0.78rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; color: var(--terracotta); margin-bottom: 0.6rem; flex-wrap: wrap;">
        <a href="{root_prefix}{city_slug}/" style="color: var(--terracotta); text-decoration: none;">{html.escape(city_name)}</a>
        <span>·</span>
        <span>{html.escape(cat_header)}</span>
        <span>·</span>
        <span style="color: var(--ink-muted); font-weight: 500; text-transform: none; letter-spacing: 0;">{html.escape(art['priceRange'])}</span>
      </div>

      <h1 style="font-family: var(--font-serif); font-size: clamp(1.65rem, 3.4vw, 2.55rem); line-height: 1.18; margin-bottom: 0.85rem;">
        {html.escape(art['title'])}
      </h1>

      <div class="article-trust-bar">
        <span class="trust-badge-text">🟢 {updated_label} · ⏱️ {read_mins} min de lectura</span>
        <a href="{wa_share_url}" target="_blank" rel="noopener" class="whatsapp-pill-btn">
          📲 Compartir plan por WhatsApp
        </a>
      </div>


      <p style="font-size: 1.05rem; color: var(--ink-secondary); margin-bottom: 1.35rem;">
        {format_inline_html(art['excerpt'])}
      </p>

      <figure style="margin: 0 0 1.4rem 0;">
        <img src="{img_src}" alt="{html.escape(img_alt)}" class="reader-hero-img" width="820" height="460" style="margin-bottom: 0.45rem;" />
        <figcaption style="font-size: 0.78rem; color: var(--ink-muted); text-align: right;">{hero_caption}</figcaption>
      </figure>

      {quick_summary_html}

      {toc_html}

      {article_map_html}

      {''.join(sections_html)}

      {affiliate_html}

      <section style="margin-top: 2.5rem;" aria-labelledby="faq-heading">
        <h2 id="faq-heading" style="font-family: var(--font-serif); font-size: 1.45rem; margin-bottom: 1rem;">
          Preguntas frecuentes
        </h2>
        {''.join(faqs_html)}
      </section>
    </article>

    <section style="margin-top: 3.5rem; padding-top: 2rem; border-top: 1px solid var(--border-hairline);">
      <div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:0.75rem;margin-bottom:1.25rem;">
        <h2 style="font-family: var(--font-serif); font-size: 1.45rem; margin: 0;">
          Más planes en {html.escape(city_name)} que te pueden gustar
        </h2>
        <a href="{root_prefix}{city_slug}/" style="color:var(--terracotta);font-weight:700;font-size:0.9rem;text-decoration:none;">
          Ver todas las guías de {html.escape(city_name)} →
        </a>
      </div>
      <div class="related-articles-grid">
        {related_cards}
      </div>
    </section>
  </main>

  {render_footer(root_prefix)}
</body>
</html>
"""
  os.makedirs(os.path.dirname(output_path), exist_ok=True)
  with open(output_path, "w", encoding="utf-8") as f:
    f.write(page_html)

  # Crear redirección limpia en la raíz /<slug>/index.html hacia /<ciudad>/<slug>/ para evitar 404 si se omite la carpeta de ciudad
  redirect_dir = os.path.join(PUBLIC_DIR, art["slug"])
  os.makedirs(redirect_dir, exist_ok=True)
  redirect_html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <title>{html.escape(art['metaTitle'])}</title>
  <link rel="canonical" href="{canonical_url}" />
  <meta name="robots" content="noindex, follow" />
  <meta http-equiv="refresh" content="0; url={canonical_url}" />
  <script>window.location.replace({json.dumps(canonical_url)});</script>
</head>
<body>
  <p>Redirigiendo a <a href="{canonical_url}">{html.escape(art['title'])}</a>...</p>
</body>
</html>
"""
  with open(os.path.join(redirect_dir, "index.html"), "w", encoding="utf-8") as f:
    f.write(redirect_html)

  if art["slug"] == f"planes-este-fin-de-semana-{city_slug}-que-hacer-hoy":
    legacy_slugs = [
        f"planes-este-fin-de-semana-{city_slug}-9-al-11-de-octubre-de-2026"
    ]
    if city_slug == "madrid":
      legacy_slugs.append("planes-puente-octubre-madrid-12-octubre-gratis")
    bust_url = f"{canonical_url}?v=20261015a"
    leg_redirect_html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <title>{html.escape(art['metaTitle'])}</title>
  <link rel="canonical" href="{canonical_url}" />
  <meta name="robots" content="noindex, follow" />
  <meta http-equiv="refresh" content="0; url={bust_url}" />
  <script>window.location.replace({json.dumps(bust_url)});</script>
</head>
<body>
  <p>Redirigiendo a <a href="{bust_url}">{html.escape(art['title'])}</a>...</p>
</body>
</html>
"""
    for legacy_slug in legacy_slugs:
      for leg_dir in (
          os.path.join(PUBLIC_DIR, legacy_slug),
          os.path.join(PUBLIC_DIR, city_slug, legacy_slug),
      ):
        os.makedirs(leg_dir, exist_ok=True)
        with open(
            os.path.join(leg_dir, "index.html"), "w", encoding="utf-8"
        ) as f:
          f.write(leg_redirect_html)



def build_map_page(articles: list):
  """Genera /mapa/index.html con todos los planes geolocalizados y redirección directa a Google Maps."""
  root_prefix = "../"
  output_path = os.path.join(PUBLIC_DIR, "mapa", "index.html")
  canonical_url = f"{SITE_URL}/mapa/"

  # Recopilar todos los pines únicos por (ciudad, nombre de lugar) para evitar duplicados exactos en la misma coordenada
  all_pins = []
  seen_coords = {}
  for art in articles:
    city = art["city"]
    city_slug = CITIES.get(city, {"slug": city.lower()})["slug"]
    art_url = f"../{city_slug}/{art['slug']}/"
    for idx, sec in enumerate(art.get("sections", []), start=1):
      venue_name = sec.get("venue", sec["heading"])
      lat = float(sec.get("lat", CITIES.get(city, {}).get("lat", 40.4168)))
      lng = float(sec.get("lng", CITIES.get(city, {}).get("lng", -3.7038)))
      # Pequeño offset si dos planes comparten exactamente la misma coordenada para que ambos pines se puedan pulsar
      coord_key = (round(lat, 4), round(lng, 4))
      occ = seen_coords.get(coord_key, 0)
      seen_coords[coord_key] = occ + 1
      if occ > 0:
        lat += 0.00045 * ((occ + 1) // 2) * (1 if occ % 2 == 1 else -1)
        lng += 0.00045 * ((occ + 1) // 2) * (1 if occ % 2 == 0 else -1)

      maps_query = urllib.parse.quote(f"{venue_name}, {city}, España")
      maps_url = f"https://www.google.com/maps/search/?api=1&query={maps_query}"
      img_rel = sec.get("image") or art.get("image", "")
      all_pins.append({
          "id": f"{art['id']}-{idx}",
          "name": venue_name,
          "heading": sec["heading"],
          "city": city,
          "category": art["category"],
          "location": sec.get("location", ""),
          "price": sec.get("price", ""),
          "lat": round(lat, 5),
          "lng": round(lng, 5),
          "image": f"../{img_rel.lstrip('/')}",
          "mapsUrl": maps_url,
          "articleUrl": f"{art_url}#plan-{idx}",
          "articleTitle": art["title"],
      })

  pins_json = json.dumps(all_pins, ensure_ascii=False)
  cities_coords_json = json.dumps(
      {
          k: {"lat": v["lat"], "lng": v["lng"], "zoom": v["zoom"]}
          for k, v in CITIES.items()
      },
      ensure_ascii=False,
  )

  map_schema = {
      "@context": "https://schema.org",
      "@type": "CollectionPage",
      "name": (
          "Mapa de Planes en Madrid, Barcelona, Valencia, Sevilla y Toledo |"
          " Qué Plan Hoy"
      ),
      "description": (
          "Mapa interactivo con todos los planes originales, gratuitos y en"
          " pareja de Qué Plan Hoy con enlace directo al pin en Google Maps."
      ),
      "url": canonical_url,
  }

  page_html = f"""{render_head("Mapa de Planes en Madrid, Barcelona, Valencia, Sevilla y Toledo | Qué Plan Hoy", "Explora en nuestro mapa interactivo más de 100 planes originales, jardines secretos y rutas gratis en Madrid, Barcelona, Valencia, Sevilla y Toledo con enlace directo a Google Maps.", canonical_url, root_prefix, [map_schema], include_leaflet=True)}
<body>
  {render_header(root_prefix, "mapa")}

  <main class="main-container">
    <section class="page-header-section" style="margin-bottom: 1.5rem;">
      <span class="hero-kicker">MAPA INTERACTIVO CON REDIRECCIÓN A GOOGLE MAPS</span>
      <h1 class="hero-title">Mapa de Planes: todos nuestros rincones geolocalizados</h1>
      <p class="hero-subtitle">
        Filtra por ciudad o tipo de plan, pulsa en cualquier chincheta para ver su fotografía real y abre directamente el pin exacto en <strong>Google Maps</strong> para calcular cómo llegar.
      </p>

      <div style="display: flex; flex-wrap: wrap; gap: 0.65rem; margin-top: 1.1rem; align-items: center;">
        <span style="font-size: 0.82rem; font-weight: 700; color: var(--ink-secondary); margin-right: 0.25rem;">Ciudad:</span>
        <button type="button" class="style-pill-btn city-map-btn active" data-city="all">Todas ({len(all_pins)})</button>
        <button type="button" class="style-pill-btn city-map-btn" data-city="Madrid">Madrid</button>
        <button type="button" class="style-pill-btn city-map-btn" data-city="Barcelona">Barcelona</button>
        <button type="button" class="style-pill-btn city-map-btn" data-city="Valencia">Valencia</button>
        <button type="button" class="style-pill-btn city-map-btn" data-city="Sevilla">Sevilla</button>
        <button type="button" class="style-pill-btn city-map-btn" data-city="Toledo">Toledo</button>
      </div>

      <div style="display: flex; flex-wrap: wrap; gap: 0.55rem; margin-top: 0.75rem; align-items: center;">
        <span style="font-size: 0.82rem; font-weight: 700; color: var(--ink-secondary); margin-right: 0.25rem;">Categoría:</span>
        <button type="button" class="style-pill-btn cat-map-btn active" data-cat="all">Todos los planes</button>
        <button type="button" class="style-pill-btn cat-map-btn" data-cat="Gratis y Baratos">💸 Gratis y baratos</button>
        <button type="button" class="style-pill-btn cat-map-btn" data-cat="Este Fin de Semana">📅 Este fin de semana</button>
        <button type="button" class="style-pill-btn cat-map-btn" data-cat="Planes Diferentes">✨ Planes diferentes</button>
        <button type="button" class="style-pill-btn cat-map-btn" data-cat="En Pareja">❤️ En pareja</button>
      </div>
    </section>

    <section style="border-radius: var(--radius-md); overflow: hidden; border: 1px solid var(--border-subtle); box-shadow: 0 8px 28px rgba(28, 25, 23, 0.07); margin-bottom: 2.25rem;">
      <div id="global-plans-map" style="width: 100%; height: 540px; z-index: 1;"></div>
    </section>

    <section aria-labelledby="pins-list-heading">
      <div style="display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 1rem; flex-wrap: wrap; gap: 0.5rem;">
        <h2 id="pins-list-heading" style="font-family: var(--font-serif); font-size: 1.45rem;">
          Planes mostrados en el mapa (<span id="visible-pins-count">{len(all_pins)}</span>)
        </h2>
      </div>
      <div id="pins-cards-grid" style="display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 280px), 1fr)); gap: 1.1rem;"></div>
    </section>
  </main>

  {render_footer(root_prefix)}

  <script>
    document.addEventListener('DOMContentLoaded', function() {{
      var allPins = {pins_json};
      var cityCoords = {cities_coords_json};
      var selectedCity = 'all';
      var selectedCat = 'all';

      // Comprobar si viene ?ciudad=Madrid en la URL
      var params = new URLSearchParams(window.location.search);
      var urlCity = params.get('ciudad');
      if (urlCity && cityCoords[urlCity]) {{
        selectedCity = urlCity;
        document.querySelectorAll('.city-map-btn').forEach(function(b) {{
          b.classList.toggle('active', b.getAttribute('data-city') === selectedCity);
        }});
      }}

      var map = L.map('global-plans-map').setView([40.2, -3.5], 6);
      var osmHotLayer = L.tileLayer('https://{{s}}.tile.openstreetmap.fr/hot/{{z}}/{{x}}/{{y}}.png', {{
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors, Tiles style by <a href="https://www.hotosm.org/" target="_blank">HOT</a>',
        maxZoom: 19
      }}).addTo(map);
      var esriStreetLayer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
        attribution: 'Tiles &copy; Esri',
        maxZoom: 19
      }});
      L.control.layers({{
        "Callejero Editorial (ES)": osmHotLayer,
        "Mapa Detallado (Esri)": esriStreetLayer
      }}, null, {{ position: 'topright' }}).addTo(map);

      var markersLayer = (typeof L.markerClusterGroup === 'function')
        ? L.markerClusterGroup({{
            showCoverageOnHover: false,
            maxClusterRadius: 42,
            spiderfyOnMaxZoom: true,
            iconCreateFunction: function(cluster) {{
              var count = cluster.getChildCount();
              var size = count > 20 ? 44 : (count > 10 ? 38 : 34);
              return L.divIcon({{
                html: '<div style="background:#c84b31;color:#fff;width:' + size + 'px;height:' + size + 'px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:13.5px;border:3px solid #fff;box-shadow:0 3px 10px rgba(28,25,23,0.35);font-family:Plus Jakarta Sans,sans-serif;">' + count + '</div>',
                className: 'custom-cluster-pin',
                iconSize: [size, size]
              }});
            }}
          }}).addTo(map)
        : L.layerGroup().addTo(map);
      var markerRefs = {{}};

      window.focusPinOnMap = function(pinId) {{
        var m = markerRefs[pinId];
        if (!m) return;
        document.getElementById('global-plans-map').scrollIntoView({{ behavior: 'smooth', block: 'center' }});
        if (typeof markersLayer.zoomToShowLayer === 'function') {{
          markersLayer.zoomToShowLayer(m, function() {{
            m.openPopup();
          }});
        }} else {{
          map.setView(m.getLatLng(), 16);
          m.openPopup();
        }}
      }};

      function renderPins(shouldRebound) {{
        markersLayer.clearLayers();
        markerRefs = {{}};
        var grid = document.getElementById('pins-cards-grid');
        grid.innerHTML = '';
        var filtered = allPins.filter(function(p) {{
          var okCity = (selectedCity === 'all' || p.city === selectedCity);
          var okCat = (selectedCat === 'all' || p.category === selectedCat);
          return okCity && okCat;
        }});

        document.getElementById('visible-pins-count').textContent = filtered.length;
        var bounds = [];

        filtered.forEach(function(p) {{
          bounds.push([p.lat, p.lng]);
          var pinColor = p.category === 'Gratis y Baratos' ? '#2e6f40' : (p.category === 'En Pareja' ? '#b83253' : '#c84b31');
          var icon = L.divIcon({{
            className: 'global-custom-pin',
            html: '<div style="background:' + pinColor + ';color:#fff;width:30px;height:30px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:13px;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,0.3);">📍</div>',
            iconSize: [30, 30],
            iconAnchor: [15, 15],
            popupAnchor: [0, -14]
          }});

          var popupHtml = '<div style="width:235px;font-family:Plus Jakarta Sans,sans-serif;">' +
            '<img src="' + p.image + '" alt="' + p.name.replace(/"/g, '&quot;') + '" style="width:100%;height:115px;object-fit:cover;border-radius:6px;margin-bottom:7px;display:block;" />' +
            '<div style="font-size:10.5px;font-weight:700;text-transform:uppercase;color:#c84b31;margin-bottom:2px;">' + p.city + ' · ' + p.category + '</div>' +
            '<div style="font-weight:700;font-size:13.5px;color:#1c1917;line-height:1.3;margin-bottom:4px;">' + p.name + '</div>' +
            '<div style="font-size:11.5px;color:#57534e;margin-bottom:4px;">' + p.location + '</div>' +
            '<div style="font-size:11.5px;font-weight:600;color:#2e6f40;margin-bottom:8px;">' + p.price + '</div>' +
            '<div style="display:flex;flex-direction:column;gap:5px;">' +
              '<a href="' + p.mapsUrl + '" target="_blank" rel="noopener" style="display:block;text-align:center;background:#c84b31;color:#fff;text-decoration:none;font-weight:600;font-size:12px;padding:6px 10px;border-radius:6px;">📍 Abrir pin en Google Maps ↗</a>' +
              '<a href="' + p.articleUrl + '" style="display:block;text-align:center;background:#f5f2eb;color:#1c1917;text-decoration:none;font-weight:600;font-size:11.5px;padding:5px 10px;border-radius:6px;border:1px solid #e5e0d5;">📖 Leer el plan completo →</a>' +
            '</div>' +
          '</div>';

          var m = L.marker([p.lat, p.lng], {{ icon: icon }}).bindPopup(popupHtml);
          markersLayer.addLayer(m);
          markerRefs[p.id] = m;

          var card = document.createElement('div');
          card.style.cssText = 'background:var(--bg-elevated);border:1px solid var(--border-subtle);border-radius:var(--radius-md);overflow:hidden;display:flex;flex-direction:column;';
          card.innerHTML =
            '<img src="' + p.image + '" alt="' + p.name.replace(/"/g, '&quot;') + '" loading="lazy" style="width:100%;height:150px;object-fit:cover;display:block;cursor:pointer;" data-pin-id="' + p.id + '" onclick="focusPinOnMap(this.dataset.pinId)" />' +
            '<div style="padding:0.95rem 1.05rem;display:flex;flex-direction:column;flex:1;">' +
              '<div style="font-size:0.73rem;font-weight:700;text-transform:uppercase;color:var(--terracotta);margin-bottom:0.25rem;">' + p.city + ' · ' + p.category + '</div>' +
              '<h3 style="font-family:var(--font-serif);font-size:1.05rem;line-height:1.28;margin-bottom:0.35rem;cursor:pointer;" data-pin-id="' + p.id + '" onclick="focusPinOnMap(this.dataset.pinId)">' + p.name + '</h3>' +
              '<p style="font-size:0.83rem;color:var(--ink-secondary);margin-bottom:0.35rem;">' + p.location + '</p>' +
              '<p style="font-size:0.82rem;font-weight:600;color:var(--olive);margin-bottom:0.85rem;">' + p.price + '</p>' +
              '<div style="margin-top:auto;display:flex;gap:0.4rem;flex-wrap:wrap;">' +
                '<button type="button" data-pin-id="' + p.id + '" onclick="focusPinOnMap(this.dataset.pinId)" style="flex:1;text-align:center;background:var(--bg-sand);color:var(--ink-primary);border:1px solid var(--border-subtle);font-weight:600;font-size:0.78rem;padding:0.48rem 0.5rem;border-radius:var(--radius-sm);cursor:pointer;">🎯 Ver en mapa</button>' +
                '<a href="' + p.mapsUrl + '" target="_blank" rel="noopener" style="flex:1;text-align:center;background:var(--terracotta);color:#fff;text-decoration:none;font-weight:600;font-size:0.78rem;padding:0.48rem 0.5rem;border-radius:var(--radius-sm);">📍 Maps ↗</a>' +
                '<a href="' + p.articleUrl + '" style="flex:1;text-align:center;background:var(--bg-sand);color:var(--ink-primary);text-decoration:none;font-weight:600;font-size:0.78rem;padding:0.48rem 0.5rem;border-radius:var(--radius-sm);border:1px solid var(--border-subtle);">Guía →</a>' +
              '</div>' +
            '</div>';
          grid.appendChild(card);
        }});

        if (shouldRebound && bounds.length > 0) {{
          if (selectedCity !== 'all' && cityCoords[selectedCity]) {{
            map.fitBounds(bounds, {{ padding: [40, 40], maxZoom: 14 }});
          }} else {{
            map.fitBounds(bounds, {{ padding: [35, 35], maxZoom: 12 }});
          }}
        }}
      }}

      document.querySelectorAll('.city-map-btn').forEach(function(btn) {{
        btn.addEventListener('click', function() {{
          document.querySelectorAll('.city-map-btn').forEach(function(b) {{ b.classList.remove('active'); }});
          btn.classList.add('active');
          selectedCity = btn.getAttribute('data-city');
          renderPins(true);
        }});
      }});

      document.querySelectorAll('.cat-map-btn').forEach(function(btn) {{
        btn.addEventListener('click', function() {{
          document.querySelectorAll('.cat-map-btn').forEach(function(b) {{ b.classList.remove('active'); }});
          btn.classList.add('active');
          selectedCat = btn.getAttribute('data-cat');
          renderPins(true);
        }});
      }});

      renderPins(true);
    }});
  </script>
</body>
</html>
"""
  os.makedirs(os.path.dirname(output_path), exist_ok=True)
  with open(output_path, "w", encoding="utf-8") as f:
    f.write(page_html)


def build_about_page():
  root_prefix = "../"
  output_path = os.path.join(PUBLIC_DIR, "sobre-nosotros", "index.html")
  canonical_url = f"{SITE_URL}/sobre-nosotros/"
  org_schema = {
      "@context": "https://schema.org",
      "@type": "AboutPage",
      "name": "Sobre Qué Plan Hoy: Por Qué Nace Esta Guía y Criterio Editorial",
      "url": canonical_url,
      "mainEntity": {
          "@type": "Organization",
          "name": "Qué Plan Hoy",
          "url": SITE_URL,
          "logo": f"{SITE_URL}/favicon-512x512.png",
          "description": (
              "Guía local e independiente de planes originales, agendas"
              " municipales de festivos, rutas paso a paso, planes gratis y"
              " citas en pareja en Madrid, Barcelona, Valencia, Sevilla y"
              " Toledo."
          ),
      },
  }
  page_html = f"""{render_head("Sobre Nosotros: Por Qué Nace Qué Plan Hoy y Criterio Editorial", "Descubre por qué nació ¿Qué Plan Hoy? (queplanhoy.es): una guía local, honesta y sin relleno para encontrar planes reales hoy y este fin de semana.", canonical_url, root_prefix, [org_schema])}
<body>
  {render_header(root_prefix, "none")}
  <main class="main-container" style="max-width: 760px;">
    <span class="hero-kicker">SOBRE QUÉ PLAN HOY · NUESTRA HISTORIA</span>
    <h1 class="hero-title" style="margin-bottom: 1.15rem;">Por qué nace ¿Qué Plan Hoy?</h1>
    <p style="font-size: 1.08rem; color: var(--ink-secondary); line-height: 1.75; margin-bottom: 1.75rem;">
      <strong>¿Qué Plan Hoy?</strong> comenzó como una pregunta que todos nos hacemos cada jueves o viernes por la tarde y que en internet casi nunca tenía una buena respuesta.
    </p>

    <section class="reader-section">
      <h2>El problema de buscar un plan hoy en internet</h2>
      <p style="margin-top: 0.65rem; line-height: 1.75;">
        La pregunta era sencilla: <em>«¿qué hacemos hoy o este puente?»</em>. Sin embargo, cada búsqueda en internet devolvía siempre lo mismo: páginas saturadas de anuncios intrusivos que tapan la pantalla del móvil, listas interminables de diez párrafos de relleno antes de decirte dónde está el sitio, notas de prensa copiadas sin verificar o las mismas recomendaciones turísticas que parecen sacadas de un folleto de hace quince años.
      </p>
      <p style="margin-top: 0.75rem; line-height: 1.75;">
        Nuestras ciudades —<strong>Madrid, Toledo, Barcelona, Valencia y Sevilla</strong>— tienen un ritmo, unos barrios y un calendario cultural vivo que ningún agregador genérico sabe contar bien. <strong>¿Qué Plan Hoy? existe para cambiar eso.</strong>
      </p>
    </section>

    <section class="reader-section" style="border-bottom: none;">
      <h2>Una guía hecha desde dentro</h2>
      <p style="margin-top: 0.65rem; line-height: 1.75;">
        Nuestro compromiso editorial se basa en tres reglas que aplicamos en cada guía que publicamos:
      </p>
      <ul style="margin: 0.9rem 0 0 1.25rem; line-height: 1.85;">
        <li style="margin-bottom: 0.55rem;"><strong>Agendas oficiales de Ayuntamientos en festivos y puentes:</strong> Cuando llega una fecha señalada, consultamos directamente los programas oficiales de los Ayuntamientos y Comunidades Autónomas para explicarte los eventos reales que suceden en la calle: recorridos de desfiles, escenarios de conciertos gratuitos en plazas, jornadas de puertas abiertas y qué bocas de Metro o calles cortadas conviene evitar.</li>
        <li style="margin-bottom: 0.55rem;"><strong>Planes de un único rincón a fondo y selecciones con sentido:</strong> No creemos en poner siempre 5 o 10 planes porque sí. Hay mañanas de domingo en las que el mejor plan es dedicarle tres horas a un único lugar explicado paso a paso (como el <em>Parque de El Capricho</em>, el <em>Laberinto de Horta</em> o la <em>Senda Ecológica del Tajo</em>), y días de lluvia en los que necesitas cinco refugios cubiertos con encanto para elegir.</li>
        <li><strong>Datos prácticos al grano (horario, transporte, precio y pin en Google Maps):</strong> Ni quien vive en la ciudad ni quien viene de escapada tiene tiempo de leer párrafos vacíos antes de saber a qué hora cierra un jardín o cuánto cuesta la entrada. Cada parada incluye dirección exacta, parada de Metro, Cercanías o autobús, precio real verificado y enlace directo al <strong>pin exacto en Google Maps</strong>.</li>
      </ul>
      <div style="margin-top: 1.5rem; display: flex; gap: 0.75rem; flex-wrap: wrap;">
        <a href="/" style="background: var(--terracotta); color: #fff; text-decoration: none; font-weight: 700; font-size: 0.9rem; padding: 0.65rem 1.2rem; border-radius: var(--radius-pill);">Explorar planes por ciudad →</a>
        <a href="/mapa/" style="background: var(--bg-sand); color: var(--ink-primary); border: 1px solid var(--border-strong); text-decoration: none; font-weight: 600; font-size: 0.9rem; padding: 0.65rem 1.2rem; border-radius: var(--radius-pill);">🗺️ Abrir Mapa Interactivo</a>
      </div>
    </section>
  </main>
  {render_footer(root_prefix)}
</body>
</html>
"""
  os.makedirs(os.path.dirname(output_path), exist_ok=True)
  with open(output_path, "w", encoding="utf-8") as f:
    f.write(page_html)


def build_privacy_cookies_page():
  output_path = os.path.join(PUBLIC_DIR, "privacidad-y-cookies", "index.html")
  root_prefix = "../"
  canonical_url = f"{SITE_URL}/privacidad-y-cookies/"
  page_html = f"""{render_head("Aviso Legal, Privacidad y Política de Cookies | Qué Plan Hoy", "Aviso legal, condiciones de uso, descargo de responsabilidad sobre eventos, política de privacidad RGPD y gestión de cookies de Qué Plan Hoy (queplanhoy.es).", canonical_url, root_prefix, [], robots="noindex, follow")}
<body>
  <script>
    (function() {{
      try {{
        var saved = localStorage.getItem('qph_cookie_consent_v1');
        var ref = document.referrer || '';
        if (!saved && ref.indexOf('queplanhoy.es') === -1 && ref.indexOf('localhost') === -1) {{
          window.location.replace('/');
        }}
      }} catch (e) {{}}
    }})();
  </script>
  {render_header(root_prefix, "none")}
  <main class="main-container" style="max-width: 760px;">
    <div style="margin-bottom: 1.35rem;">
      <a href="/" style="display:inline-flex;align-items:center;gap:0.45rem;background:var(--terracotta);color:#fff;text-decoration:none;font-weight:700;font-size:0.9rem;padding:0.6rem 1.1rem;border-radius:10px;box-shadow:0 4px 12px rgba(200,75,49,0.22);">← Ir a la página principal de planes</a>
    </div>
    <span class="hero-kicker">INFORMACIÓN LEGAL · RGPD, LOPDGDD Y LSSI-CE</span>
    <h1 class="hero-title" style="margin-bottom: 1.1rem;">Aviso Legal, Privacidad y Política de Cookies</h1>
    <p style="font-size: 1.02rem; color: var(--ink-secondary); line-height: 1.7; margin-bottom: 1.65rem;">
      En <strong>¿Qué Plan Hoy?</strong> (<code>queplanhoy.es</code>) apostamos por la transparencia y la claridad, sin letra pequeña. En esta página encontrarás las condiciones de uso de nuestra guía, el alcance de la información publicada sobre eventos y cómo protegemos tu privacidad conforme al Reglamento General de Protección de Datos (RGPD).
    </p>

    <section class="reader-section">
      <h2>1. Finalidad del sitio web y condiciones de uso</h2>
      <p style="margin-top: 0.55rem; line-height: 1.72;">
        <strong>¿Qué Plan Hoy?</strong> (<code>https://queplanhoy.es</code>) es una guía cultural y de ocio independiente de acceso gratuito que publica y selecciona información sobre eventos municipales, rutas urbanas, patrimonio histórico y actividades en ciudades de España (Madrid, Barcelona, Valencia, Sevilla y Toledo). El acceso y navegación por el sitio web son gratuitos y atribuyen la condición de usuario, implicando la aceptación del presente Aviso Legal y Política de Privacidad.
      </p>
    </section>

    <section class="reader-section">
      <h2>2. Descargo de responsabilidad sobre la información de eventos, horarios y precios</h2>
      <p style="margin-top: 0.55rem; line-height: 1.72;">
        Los detalles de los eventos, monumentos, museos, jardines y actividades publicados en <strong>queplanhoy.es</strong> (incluyendo fechas, horarios de apertura, tarifas, franjas de entrada gratuita, recorridos de desfiles y ubicaciones) se obtienen y contrastan a partir de fuentes oficiales municipales (Ayuntamientos y Comunidades Autónomas), organismos públicos, recintos culturales y plataformas oficiales de venta en el momento de su redacción.
      </p>
      <p style="margin-top: 0.65rem; line-height: 1.72;">
        No obstante, los organizadores, ayuntamientos o recintos pueden modificar horarios, tarifas, aforos o cancelar actividades sin previo aviso (por ejemplo, por alertas meteorológicas en parques históricos o cambios de protocolo en actos oficiales). Por ello, <strong>¿Qué Plan Hoy? ofrece esta información con fines informativos y orientativos, y no asume responsabilidad por cambios imprevistos, cancelaciones, errores u omisiones de terceros</strong>. Recomendamos verificar siempre los detalles actualizados directamente en la web oficial del organizador o recinto antes de desplazarse.
      </p>
    </section>

    <section class="reader-section">
      <h2>3. Enlaces a terceros y transparencia de afiliación</h2>
      <p style="margin-top: 0.55rem; line-height: 1.72;">
        Para facilitar la planificación al lector, nuestras guías incluyen enlaces externos tanto a portales institucionales y webs oficiales de museos como a plataformas autorizadas de reserva de entradas y visitas guiadas.
      </p>
      <p style="margin-top: 0.65rem; line-height: 1.72;">
        Algunos de estos enlaces son enlaces de afiliación: si reservas tu entrada a través de ellos, <em>Qué Plan Hoy</em> puede recibir una pequeña comisión del proveedor sin que ello suponga ningún sobrecoste ni variación en el precio oficial para ti. Cualquier compra o reserva se celebra única y exclusivamente entre el usuario y la plataforma proveedora correspondiente; <em>Qué Plan Hoy</em> no interviene en la transacción ni asume responsabilidad sobre la prestación del servicio de dichos terceros.
      </p>
    </section>

    <section class="reader-section">
      <h2>4. Política de Cookies y cómo configurar tu consentimiento</h2>
      <p style="margin-top: 0.55rem; line-height: 1.72;">
        Al navegar por <strong>queplanhoy.es</strong> se pueden emplear dos tipos de almacenamiento local o cookies:
      </p>
      <ul style="margin: 0.85rem 0 0 1.25rem; line-height: 1.8;">
        <li style="margin-bottom: 0.45rem;"><strong>Almacenamiento técnico y de preferencias (Estrictamente necesario):</strong> Guarda en tu propio navegador (<code>localStorage</code>) tu decisión sobre el aviso de cookies (<code>qph_cookie_consent_v1</code>), recuerda la última ciudad que has consultado en la portada (<code>qph_preferred_city</code>) para no mezclarte planes de otras ciudades y permite visualizar los mapas interactivos de OpenStreetMap / Leaflet.</li>
        <li><strong>Cookies de atribución y reserva de entradas (Terceros):</strong> Cuando aceptas las cookies o interactúas con enlaces de plataformas colaboradoras de entradas, estos proveedores pueden utilizar una cookie técnica de atribución para reconocer que la visita procede de <em>Qué Plan Hoy</em>.</li>
      </ul>
      <p style="margin-top: 0.8rem; line-height: 1.72;">
        <strong>Retirada o cambio del consentimiento en 1 clic:</strong> De conformidad con el artículo 13.2.c) del RGPD, puedes cambiar o retirar tu consentimiento en cualquier momento pulsando en <button type="button" onclick="window.openCookieBanner && window.openCookieBanner()" style="background:none;border:none;padding:0;font:inherit;color:var(--terracotta);font-weight:700;cursor:pointer;text-decoration:underline;">Configurar cookies</button> (también disponible en el pie de página de toda la web) o eliminando los datos de navegación desde la configuración de tu navegador.
      </p>
    </section>

    <section class="reader-section">
      <h2>5. Protección de datos personales y derechos RGPD / AEPD</h2>
      <p style="margin-top: 0.55rem; line-height: 1.72;">
        En <strong>queplanhoy.es</strong> no exigimos registro de usuarios, no contamos con formularios que recopilen datos personales identificables ni vendemos ni cedemos listados de datos a terceros. Los únicos datos técnicos tratados durante la navegación (como la dirección IP necesaria para servir las páginas a través de la infraestructura de alojamiento web en GitHub Pages) se procesan sobre la base del interés legítimo para garantizar la seguridad técnica y el funcionamiento del servicio.
      </p>
      <p style="margin-top: 0.65rem; line-height: 1.72;">
        Como usuario, la normativa europea (RGPD) y española (LOPDGDD) te garantiza en todo momento el ejercicio de los siguientes derechos:
      </p>
      <ul style="margin: 0.75rem 0 0 1.25rem; line-height: 1.8;">
        <li><strong>Derecho de acceso, rectificación y supresión (derecho al olvido).</strong></li>
        <li><strong>Derecho a la limitación del tratamiento, portabilidad y oposición.</strong></li>
        <li><strong>Derecho a presentar una reclamación ante la Autoridad de Control:</strong> Si consideras que el tratamiento de datos vulnera la normativa vigente, tienes derecho a acudir ante la <strong>Agencia Española de Protección de Datos (AEPD)</strong> a través de su sede electrónica oficial en <a href="https://www.aepd.es/" target="_blank" rel="noopener noreferrer" style="color:var(--terracotta);font-weight:600;">https://www.aepd.es/</a>.</li>
      </ul>
    </section>

    <section class="reader-section" style="border-bottom: none;">
      <h2>6. Propiedad intelectual y prohibición de extracción automatizada</h2>
      <p style="margin-top: 0.55rem; line-height: 1.72;">
        El diseño editorial, la estructura, el código fuente, los textos originales de las rutas, los mapas interactivos, el logotipo y las creatividades gráficas propias de <strong>¿Qué Plan Hoy?</strong> están protegidos por la legislación española e internacional sobre propiedad intelectual e industrial. Queda expresamente prohibida la reproducción, distribución, reutilización o extracción sistemática o automatizada (<em>web scraping</em>) de los contenidos de este sitio web con fines comerciales o para la creación o entrenamiento de servicios competidores sin autorización expresa.
      </p>
    </section>
  </main>
  {render_footer(root_prefix)}
</body>
</html>
"""
  os.makedirs(os.path.dirname(output_path), exist_ok=True)
  with open(output_path, "w", encoding="utf-8") as f:
    f.write(page_html)


def _article_lastmod(art: dict, fallback: str) -> str:
  return str(art.get("modifiedAt") or art.get("publishedAt") or fallback)


def _format_rfc2822_date(iso_str: str, hour_offset: int = 9) -> str:
  try:
    dt = datetime.strptime(iso_str[:10], "%Y-%m-%d").replace(
        hour=hour_offset % 24, minute=0, second=0, tzinfo=timezone.utc
    )
  except (TypeError, ValueError):
    dt = datetime(2026, 11, 18, 9, 0, 0, tzinfo=timezone.utc)
  return email.utils.format_datetime(dt)


def optimize_large_images(max_kb: int = 220, quality: int = 82, max_width: int = 1280):
  """Comprime imágenes JPG > max_kb a max_width px progresivo manteniendo >=20 KB (Core Web Vitals / Discover)."""
  magick_bin = shutil.which("magick") or shutil.which("convert")
  if not magick_bin:
    return
  img_root = os.path.join(PUBLIC_DIR, "images")
  candidates = glob.glob(os.path.join(img_root, "**", "*.jpg"), recursive=True) + glob.glob(
      os.path.join(img_root, "**", "*.jpeg"), recursive=True
  )
  optimized_count = 0
  saved_bytes = 0
  for path in candidates:
    orig_size = os.path.getsize(path)
    if orig_size <= max_kb * 1024:
      continue
    tmp_path = f"{path}.opt.jpg"
    try:
      subprocess.run(
          [
              magick_bin,
              path,
              "-strip",
              "-interlace",
              "Plane",
              "-sampling-factor",
              "4:2:0",
              "-resize",
              f"{max_width}x>",
              "-quality",
              str(quality),
              tmp_path,
          ],
          check=True,
          stdout=subprocess.DEVNULL,
          stderr=subprocess.DEVNULL,
      )
      if os.path.exists(tmp_path):
        new_size = os.path.getsize(tmp_path)
        if 20000 <= new_size < orig_size:
          os.replace(tmp_path, path)
          optimized_count += 1
          saved_bytes += orig_size - new_size
        else:
          os.remove(tmp_path)
    except Exception:
      if os.path.exists(tmp_path):
        os.remove(tmp_path)
  if optimized_count:
    print(
        f"[OK] Imágenes optimizadas para LCP/Discover: {optimized_count} archivos (-{saved_bytes // 1024} KB)."
    )


def regenerate_sitemap(articles: list):
  today = date.today().isoformat()
  art_dates = [_article_lastmod(a, today) for a in articles]
  site_lastmod = max(art_dates) if art_dates else today
  urls = [
      f"  <url>\n    <loc>{SITE_URL}/</loc>\n    <lastmod>{site_lastmod}</lastmod>\n"
      "    <changefreq>daily</changefreq>\n    <priority>1.0</priority>\n "
      " </url>",
      f"  <url>\n    <loc>{SITE_URL}/mapa/</loc>\n   "
      f" <lastmod>{site_lastmod}</lastmod>\n    <changefreq>weekly</changefreq>\n   "
      " <priority>0.9</priority>\n  </url>",
      f"  <url>\n    <loc>{SITE_URL}/sobre-nosotros/</loc>\n   "
      " <lastmod>2026-10-07</lastmod>\n    <changefreq>monthly</changefreq>\n   "
      " <priority>0.6</priority>\n  </url>",
  ]
  for city_name, info in CITIES.items():
    c_slug = info["slug"]
    city_dates = [_article_lastmod(a, today) for a in articles if a.get("city") == city_name]
    city_lastmod = max(city_dates) if city_dates else site_lastmod
    urls.append(
        f"  <url>\n    <loc>{SITE_URL}/{c_slug}/</loc>\n   "
        f" <lastmod>{city_lastmod}</lastmod>\n    <changefreq>weekly</changefreq>\n   "
        " <priority>0.9</priority>\n  </url>"
    )
  for art in articles:
    c_slug = CITIES.get(art["city"], {"slug": art["city"].lower()})["slug"]
    art_lastmod = _article_lastmod(art, today)
    urls.append(
        f"  <url>\n    <loc>{SITE_URL}/{c_slug}/{art['slug']}/</loc>\n   "
        f" <lastmod>{art_lastmod}</lastmod>\n    <changefreq>weekly</changefreq>\n   "
        " <priority>0.8</priority>\n  </url>"
    )
  sitemap_path = os.path.join(PUBLIC_DIR, "sitemap.xml")
  with open(sitemap_path, "w", encoding="utf-8") as f:
    f.write(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


def regenerate_rss_feed(articles: list):
  """Genera public/feed.xml (RSS 2.0 con imágenes) para autopublicación automática en Pinterest Business."""
  items_xml = []
  for idx, art in enumerate(articles):
    c_slug = CITIES.get(art["city"], {"slug": art["city"].lower()})["slug"]
    art_url = f"{SITE_URL}/{c_slug}/{art['slug']}/"
    img_rel = art.get("image", "").lstrip("/")
    img_url = f"{SITE_URL}/{img_rel}"
    img_abs = os.path.join(PUBLIC_DIR, img_rel)
    img_len = os.path.getsize(img_abs) if os.path.exists(img_abs) else 150000
    title_esc = html.escape(art["title"])
    desc_esc = html.escape(art.get("metaDescription", art.get("excerpt", "")))
    pub_rfc = _format_rfc2822_date(
        art.get("publishedAt", "2026-11-18"), hour_offset=max(8, 20 - (idx % 12))
    )
    items_xml.append(
        "    <item>\n"
        f"      <title>{title_esc}</title>\n"
        f"      <link>{art_url}</link>\n"
        f'      <guid isPermaLink="true">{art_url}</guid>\n'
        f"      <description>{desc_esc}</description>\n"
        f"      <category>{html.escape(art.get('city', 'España'))}</category>\n"
        f"      <pubDate>{pub_rfc}</pubDate>\n"
        f'      <enclosure url="{img_url}" type="image/jpeg" length="{img_len}" />\n'
        f'      <media:content url="{img_url}" medium="image" type="image/jpeg" />\n'
        "    </item>"
    )

  rss_content = (
      '<?xml version="1.0" encoding="UTF-8"?>\n'
      '<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"'
      ' xmlns:atom="http://www.w3.org/2005/Atom">\n'
      "  <channel>\n"
      "    <title>Qué Plan Hoy | Guías y Planes Originales en Madrid, Barcelona, Valencia, Sevilla y Toledo</title>\n"
      f"    <link>{SITE_URL}/</link>\n"
      "    <description>Guía local de planes originales, agenda de este fin de semana, rutas paso a paso, jardines secretos y planes gratis.</description>\n"
      "    <language>es-ES</language>\n"
      f'    <atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml" />\n'
      + "\n".join(items_xml)
      + "\n  </channel>\n</rss>\n"
  )
  with open(os.path.join(PUBLIC_DIR, "feed.xml"), "w", encoding="utf-8") as f:
    f.write(rss_content)


def validate_articles_quality(articles: list):
  """Valida de forma estricta la calidad editorial y técnica de todos los artículos antes de generar la web.

  Bloquea el build con ValueError si detecta:
  - Titulares repetidos o textos automáticos tipo 'Agenda en vivo', 'Qué hacer este fin de semana en...' dentro de secciones.
  - Subtítulos (heading), lugares (venue) o pies de foto (imageAlt) idénticos o duplicados.
  - Imágenes inexistentes, corruptas (<15 KB) o repetidas (mismo archivo o mismo hash MD5) dentro de un mismo artículo.
  """
  import hashlib
  import re

  errors = []
  global_md5_owners = {}
  forbidden_phrases = [
      "agenda en vivo",
      "planes de emergencia",
      "abre pin en google maps",
      "qué hacer este fin de semana en",
      "que hacer este fin de semana en",
      "los mejores planes para disfrutar",
  ]
  forbidden_media_credits = [
      "time out",
      "madrid secreto",
      "barcelona secreta",
      "valencia secreta",
      "sevilla secreta",
      "prensa ibérica",
      "prensa iberica",
      "el confidencial",
      "20minutos",
      "la razón",
      "la razon",
      "cadena ser",
      "rtve",
      "diario de sevilla",
      "valencia extra",
      "el país",
      "el pais",
      "el mundo",
      "la vanguardia",
      "el periódico",
      "el periodico",
      "the new barcelona post",
      "viajando por el mundo mundial",
      "rutas de toledo",
      "andalunet",
      "el gourmet",
  ]
  forbidden_media_regex = re.compile(r"\babc\b", re.IGNORECASE)

  for art in articles:
    slug = art.get("slug", "<sin-slug>")
    title = art.get("title", "").strip()
    excerpt = art.get("excerpt", "").strip()
    meta_desc = art.get("metaDescription", "").strip()
    if not title or len(title) < 18:
      errors.append(f"[{slug}] Título demasiado corto o vacío: {title!r}")
    for req_field in ("metaTitle", "metaDescription", "city", "category", "priceRange", "publishedAt"):
      if not art.get(req_field):
        errors.append(f"[{slug}] Falta campo obligatorio {req_field!r}.")

    if art.get("category") == "Este Fin de Semana":
      wd = art.get("weekendDates", "").strip()
      wd_match = re.search(
          r"\b(\d{1,2})(?:\s+de\s+[a-záéíóú]+)?\s+al\s+(?:[a-záéíóú]+\s+)?(\d{1,2})\s+de\s+([a-záéíóú]+)",
          wd.lower(),
      )
      if not wd_match:
        errors.append(
            f"[{slug}] Artículo de 'Este Fin de Semana' sin rango válido en weekendDates={wd!r}."
        )
      else:
        wd_tuple = (wd_match.group(1), wd_match.group(2), wd_match.group(3))
        for field_name, field_val in [
            ("title", title),
            ("excerpt", excerpt),
            ("metaDescription", meta_desc),
        ]:
          found_ranges = re.findall(
              r"\b(\d{1,2})(?:\s+de\s+[a-záéíóú]+)?\s+al\s+(?:[a-záéíóú]+\s+)?(\d{1,2})\s+de\s+([a-záéíóú]+)",
              field_val.lower(),
          )
          if not found_ranges:
            errors.append(
                f"[{slug}] Desajuste de fechas: weekendDates={wd!r} NO aparece en {field_name} ({field_val!r})."
            )
          for r_tuple in found_ranges:
            if r_tuple != wd_tuple:
              errors.append(
                  f"[{slug}] Fecha de otro fin de semana detectada en {field_name}: {r_tuple} != {wd_tuple}."
              )

    hero_img = art.get("image", "").lstrip("/")
    hero_credit = art.get("imageCredit", "").strip()
    hero_credit_low = hero_credit.lower()
    if any(m in hero_credit_low for m in forbidden_media_credits) or forbidden_media_regex.search(hero_credit):
      errors.append(
          f"[{slug} · Hero] Crédito de medio/revista de terceros PROHIBIDO: {hero_credit!r}"
      )
    art_city_low = art.get("city", "").strip().lower()
    other_cities_list = [c for c in ("madrid", "barcelona", "valencia", "sevilla", "toledo") if c != art_city_low]
    for oc in other_cities_list:
      if oc in hero_credit_low:
        errors.append(
            f"[{slug} · Hero] Posible foto de otra ciudad ({oc}) en artículo de {art.get('city')}: {hero_credit!r}"
        )
    hero_abs = os.path.join(PUBLIC_DIR, hero_img)
    seen_sec_imgs = set()
    seen_sec_md5 = set()
    if not hero_img or not os.path.exists(hero_abs):
      errors.append(f"[{slug}] Imagen principal no existe: {hero_img!r}")
    elif os.path.getsize(hero_abs) < 15000:
      errors.append(f"[{slug}] Imagen principal demasiado pequeña (<15 KB): {hero_img!r}")
    else:
      with open(hero_abs, "rb") as fp:
        hero_md5 = hashlib.md5(fp.read()).hexdigest()
      seen_sec_imgs.add(hero_img)
      seen_sec_md5.add(hero_md5)
      if hero_md5 in global_md5_owners:
        errors.append(
            f"[{slug} · Hero] Imagen duplicada con {global_md5_owners[hero_md5]}: {hero_img!r}"
        )
      global_md5_owners[hero_md5] = f"{slug} (Hero)"

    if art.get("layout") == "full_guide":
      full_paras = art.get("fullGuideParagraphs", [])
      total_chars = len(art.get("intro", "").strip()) + sum(len(p.strip()) for p in full_paras)
      if total_chars < 1500:
        errors.append(f"[{slug}] Guía completa demasiado breve ({total_chars} caracteres).")
      rm = art.get("routeMap") or {}
      if not rm.get("stops") or len(rm.get("stops", [])) < 4:
        errors.append(f"[{slug}] Guía completa sin mapa de recorrido válido (routeMap.stops < 4).")
      continue

    sections = art.get("sections", [])
    if not sections:
      errors.append(f"[{slug}] El artículo no tiene ninguna sección.")
      continue

    seen_headings = set()
    seen_venues = set()

    for idx, sec in enumerate(sections, start=1):
      h = sec.get("heading", "").strip()
      v = sec.get("venue", "").strip()
      alt = sec.get("imageAlt", "").strip()
      sec_credit = sec.get("imageCredit", "").strip()
      sec_credit_low = sec_credit.lower()
      if any(m in sec_credit_low for m in forbidden_media_credits) or forbidden_media_regex.search(sec_credit):
        errors.append(
            f"[{slug} · Sec {idx}] Crédito de medio/revista de terceros PROHIBIDO: {sec_credit!r}"
        )
      for oc in other_cities_list:
        if oc in sec_credit_low:
          errors.append(
              f"[{slug} · Sec {idx}] Posible foto de otra ciudad ({oc}) en artículo de {art.get('city')}: {sec_credit!r}"
          )
      content = sec.get("content", "").strip()
      s_img = sec.get("image", "").lstrip("/")

      h_clean = re.sub(r"^\d+\.\s*", "", h).strip().lower()
      v_low = v.lower()
      alt_low = alt.lower()

      for phrase in forbidden_phrases:
        if phrase in h.lower() or phrase in v_low or phrase in content.lower() or phrase in alt_low:
          errors.append(
              f"[{slug} · Sec {idx}] Frase prohibida o titular genérico detectado ({phrase!r}) en heading/venue/content."
          )

      if h_clean in seen_headings:
        errors.append(f"[{slug} · Sec {idx}] Subtítulo (heading) repetido: {h!r}")
      seen_headings.add(h_clean)

      if v_low in seen_venues:
        errors.append(f"[{slug} · Sec {idx}] Nombre de lugar (venue) repetido: {v!r}")
      seen_venues.add(v_low)

      if alt_low and (alt_low == h.lower() or alt_low == h_clean or alt_low == v_low):
        errors.append(
            f"[{slug} · Sec {idx}] El pie de foto (imageAlt) repite exactamente el título o venue: {alt!r}"
        )

      if len(content) < 140:
        errors.append(
            f"[{slug} · Sec {idx}] Contenido demasiado breve ({len(content)} caracteres)."
        )

      if "**" in format_inline_html(content):
        errors.append(
            f"[{slug} · Sec {idx}] Sintaxis Markdown sin cerrar (**) detectada en content."
        )

      if not s_img:
        errors.append(f"[{slug} · Sec {idx}] Falta imagen en la sección.")
      else:
        s_abs = os.path.join(PUBLIC_DIR, s_img)
        if not os.path.exists(s_abs):
          errors.append(f"[{slug} · Sec {idx}] Imagen no existe en disco: {s_img!r}")
        else:
          if os.path.getsize(s_abs) < 15000:
            errors.append(f"[{slug} · Sec {idx}] Imagen corrupta o <15 KB: {s_img!r}")
          with open(s_abs, "rb") as fp:
            md5_val = hashlib.md5(fp.read()).hexdigest()
          if s_img in seen_sec_imgs or md5_val in seen_sec_md5:
            errors.append(
                f"[{slug} · Sec {idx}] Imagen repetida dentro del mismo artículo: {s_img!r}"
            )
          elif md5_val in global_md5_owners:
            errors.append(
                f"[{slug} · Sec {idx}] Imagen duplicada con {global_md5_owners[md5_val]}: {s_img!r}"
            )
          seen_sec_imgs.add(s_img)
          seen_sec_md5.add(md5_val)
          global_md5_owners[md5_val] = f"{slug} (Sec {idx})"

  if errors:
    err_msg = "\n".join(f"  - {e}" for e in errors)
    raise ValueError(
        f"[BLOQUEO DE CALIDAD EDITORIAL] Se encontraron {len(errors)} errores en articles.json:\n{err_msg}"
    )


def build_all():
  optimize_large_images()
  with open(ARTICLES_FILE, "r", encoding="utf-8") as f:
    articles = json.load(f)

  validate_articles_quality(articles)

  build_listing_page(
      articles=articles,
      output_path=os.path.join(PUBLIC_DIR, "index.html"),
      title=(
          "Qué Plan Hoy | Qué Planes Hacer Hoy y Este Fin de Semana en Madrid,"
          " Barcelona, Valencia, Sevilla y Toledo"
      ),
      description=(
          "¿Qué planes hacer hoy o este fin de semana? Guía local de rutas"
          " paso a paso, ferias, ideas gratis, citas en pareja y"
          " mapa interactivo en Madrid, Barcelona, Valencia, Sevilla y Toledo."
      ),
      canonical_url=f"{SITE_URL}/",
      h1="Planes originales en tu ciudad: qué hacer fuera de lo típico",
      subtitle=(
          "Rutas explicadas paso a paso, ferias de fin de semana,"
          " jardines secretos y citas en pareja en Madrid, Barcelona,"
          " Valencia, Sevilla y Toledo."
      ),
      kicker="GUÍA EDITORIAL DE PLANES",
      root_prefix="",
      active_city="all",
  )

  for city_name, info in CITIES.items():
    city_articles = [a for a in articles if a["city"] == city_name]
    build_listing_page(
        articles=city_articles,
        output_path=os.path.join(PUBLIC_DIR, info["slug"], "index.html"),
        title=info["metaTitle"],
        description=info["metaDesc"],
        canonical_url=f"{SITE_URL}/{info['slug']}/",
        h1=info["h1"],
        subtitle=info["intro"],
        kicker=f"GUÍA DE {city_name.upper()}",
        root_prefix="../",
        active_city=city_name,
    )

  for art in articles:
    build_article_page(art, articles)

  build_map_page(articles)
  build_about_page()
  build_privacy_cookies_page()
  regenerate_sitemap(articles)
  regenerate_rss_feed(articles)
  with open(os.path.join(PUBLIC_DIR, "CNAME"), "w", encoding="utf-8") as f:
    f.write("queplanhoy.es\n")
  with open(
      os.path.join(PUBLIC_DIR, "googleb24ffbb97ddb75f6.html"),
      "w",
      encoding="utf-8",
  ) as f:
    f.write("google-site-verification: googleb24ffbb97ddb75f6.html")
  print(
      "[OK] Sitio estático E-E-A-T generado: Portada + 5 ciudades +"
      f" {len(articles)} guías + /mapa/ + /sobre-nosotros/ + /privacidad-y-cookies/ + CNAME + sitemap.xml + feed.xml."
  )


if __name__ == "__main__":
  build_all()

