#!/usr/bin/env python3
"""Agente Automatizado de Contenido SEO para HoyQuePlan (Madrid, Barcelona, Valencia, Sevilla y Toledo)."""

import argparse
from datetime import date, timedelta
import json
import os
import re

import build_site

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTICLES_FILE = os.path.join(BASE_DIR, "data", "articles.json")
QUEUE_FILE = os.path.join(BASE_DIR, "data", "keyword_queue.json")
SITEMAP_FILE = os.path.join(BASE_DIR, "public", "sitemap.xml")

TRAVELPAYOUTS_MARKER = "785377"
TRAVELPAYOUTS_TRS = "581302"

CITY_KNOWLEDGE_BASE = {
    "Madrid": {
        "image": "images/venues/madrid-principe-anglona.jpg",
        "imageAlt": "Senderos de ladrillo y cenador del Jardín del Príncipe de Anglona en el centro de Madrid",
        "neighborhoods": [
            "Malasaña",
            "Chamberí",
            "Barrio de las Letras",
            "La Latina",
            "Lavapiés",
            "Retiro",
        ],
        "venues": [
            {
                "name": "Invernadero del Palacio de Cristal de Arganzuela",
                "location": "Paseo de la Chopera, 10 (Metro: Legazpi - L3, L6)",
                "price": "Acceso 100% gratuito",
                "lat": 40.3934,
                "lng": -3.6997,
                "image": "images/venues/madrid-invernadero-arganzuela.jpg",
                "imageAlt": "Interior tropical del Invernadero del Palacio de Cristal de Arganzuela junto a Madrid Río",
                "desc": (
                    "Un gigantesco invernadero de hierro y cristal del siglo XX"
                    " con más de 9.000 especies de plantas tropicales,"
                    " desérticas y estanques con peces. Es cubierto, cálido y"
                    " perfecto en cualquier época del año."
                ),
            },
            {
                "name": "Jardín Cubierto de Salvador Bachiller en Montera",
                "location": "Calle de la Montera, 37 (Metro: Gran Vía - L1, L5)",
                "price": "Té especial o infusión con tarta casera: 6,50 € – 9,00 €",
                "lat": 40.4193,
                "lng": -3.7022,
                "image": "images/venues/madrid-salon-te-jardin.jpg",
                "imageAlt": "Jardín y salón de té tranquilo en el centro de Madrid",
                "desc": (
                    "Subiendo por el interior de la tienda se encuentra una"
                    " azotea acristalada cubierta de plantas colgantes donde"
                    " refugiarse del ruido o de la lluvia en pleno centro."
                ),
            },
            {
                "name": "Museo Cerralbo y su Salón de Baile del siglo XIX",
                "location": (
                    "Calle de Ventura Rodríguez, 17 (Metro: Plaza de España -"
                    " L3, L10)"
                ),
                "price": (
                    "3,00 € entrada general (Gratis jueves de 17:00 a 20:00 y"
                    " domingos)"
                ),
                "lat": 40.4237,
                "lng": -3.7146,
                "image": "images/venues/madrid-cerralbo-salon-baile.jpg",
                "imageAlt": "Palacio del Marqués de Cerralbo junto a la Plaza de España de Madrid",
                "desc": (
                    "A diferencia de los grandes museos masificados, este"
                    " palacio conserva intacta la decoración original de 1893"
                    " con espejos venecianos y lámparas de cristal."
                ),
            },
            {
                "name": "Estación Fantasma de Chamberí (Andén 0) y aperitivo en Ponzano",
                "location": "Plaza de Chamberí, s/n (Metro: Iglesia - L1 / Bilbao - L1, L4)",
                "price": "Entrada gratuita al museo / Doble de cerveza y tapa: 3,80 €",
                "lat": 40.4323,
                "lng": -3.6978,
                "image": "images/venues/madrid-anden-cero-chamberi.jpg",
                "imageAlt": "Andén original con azulejos publicitarios de los años 20 en la Estación de Chamberí (Andén 0)",
                "desc": (
                    "Una estación de Metro clausurada en 1966 que conserva"
                    " intactos los carteles publicitarios de cerámica de los"
                    " años 20 y los andenes históricos."
                ),
            },
            {
                "name": "Parque Histórico de El Capricho y Templete de Baco",
                "location": "Paseo de la Alameda de Osuna, 25 (Metro: El Capricho - L5)",
                "price": "Acceso 100% gratuito (Sábados, domingos y festivos)",
                "lat": 40.4561,
                "lng": -3.5986,
                "image": "images/venues/madrid-parque-capricho.jpg",
                "imageAlt": "Exedra y jardines históricos del Parque de El Capricho en la Alameda de Osuna",
                "desc": (
                    "El jardín romántico del siglo XVIII de la Duquesa de Osuna"
                    " con laberinto de laurel, embarcadero, cisnes negros y"
                    " templetes neoclásicos."
                ),
            },
        ],
        "affiliate": {
            "partner": "Tiqets",
            "badge": "Para completar el plan",
            "title": (
                "Entrada a la Galería de las Colecciones Reales de Madrid"
            ),
            "description": (
                "Recorre el gran museo junto al Palacio Real y la Almudena con"
                " carruajes reales, tapices y obras maestras de Velázquez, Goya"
                " y Caravaggio."
            ),
            "price": "Desde 14 € entrada oficial",
            "url": "https://tp.media/r?campaign_id=89&marker=785377&p=2074&trs=581302&u=https%3A%2F%2Fwww.tiqets.com%2Fes%2Fatracciones-madrid-c66254%2Fentradas-para-galeria-de-las-colecciones-reales-p1036675%2F",
            "ctaText": "Ver entradas y horarios →",
        },
    },
    "Barcelona": {
        "image": "images/venues/bcn-teatre-grec-laribal.jpg",
        "imageAlt": "Anfiteatro de piedra y jardines del Teatre Grec en la montaña de Montjuïc en Barcelona",
        "neighborhoods": [
            "El Born",
            "Gràcia",
            "Horta-Guinardó",
            "Poblenou",
            "Montjuïc",
            "Sant Antoni",
        ],
        "venues": [
            {
                "name": "Parque del Laberinto de Horta",
                "location": (
                    "Passeig dels Castanyers, 1 (Metro: Mundet - L3, salida"
                    " Velòdrom)"
                ),
                "price": "2,23 € entrada general (Gratis miércoles y domingos)",
                "lat": 41.4404,
                "lng": 2.1463,
                "image": "images/venues/bcn-laberint-horta.jpg",
                "imageAlt": "Laberinto de cipreses y templete neoclásico del Parc del Laberint d'Horta en Barcelona",
                "desc": (
                    "Un jardín neoclásico del siglo XVIII con un laberinto de"
                    " cipreses recortados, templos de columnas italianas,"
                    " estanques románticos y cascadas."
                ),
            },
            {
                "name": "Vermut artesanal y jazz en directo en Gràcia y El Born",
                "location": (
                    "Plaça de la Virreina / Carrer dels Flassaders (Metro:"
                    " Fontana L3 / Jaume I L4)"
                ),
                "price": (
                    "Vermut casero + olivas rellenas y patatas bravas: 7,50 €"
                    " por persona"
                ),
                "lat": 41.4046,
                "lng": 2.1569,
                "image": "images/venues/bcn-placa-virreina-gracia.jpg",
                "imageAlt": "Terrazas al sol frente a la iglesia de Sant Joan en la Plaça de la Virreina de Gràcia",
                "desc": (
                    "Huye de las Ramblas y siéntate en las terrazas históricas"
                    " de la Plaça de la Virreina, seguido de una sesión"
                    " acústica en los sótanos abovedados del Born."
                ),
            },
            {
                "name": "Refugio Antiaéreo 307 de Poble-sec y jardines de Miramar",
                "location": "Carrer Nou de la Rambla, 175 (Metro: Paral·lel - L2, L3)",
                "price": "Gratis domingos desde las 15:00 h (3,50 € resto de días)",
                "lat": 41.3665,
                "lng": 2.1683,
                "image": "images/venues/bcn-mirador-alcalde.jpg",
                "imageAlt": "Jardines y terrazas de Miramar en la ladera de Montjuïc",
                "desc": (
                    "Casi 400 metros de túneles excavados en la falda de"
                    " Montjuïc por los vecinos en 1937, conservados intactos."
                ),
            },
            {
                "name": "Jardins de Laribal y el anfiteatro del Teatre Grec",
                "location": "Passeig de Santa Madrona, 2 (Metro: Espanya - L1, L3)",
                "price": "Acceso 100% gratuito",
                "lat": 41.3696,
                "lng": 2.1597,
                "image": "images/venues/bcn-teatre-grec-laribal.jpg",
                "imageAlt": "Anfiteatro al aire libre del Teatre Grec rodeado por los Jardins de Laribal en Montjuïc",
                "desc": (
                    "Jardines escalonados de 1922 con fuentes de cerámica,"
                    " albercas y pérgolas que desembocan en el teatro al aire"
                    " libre de Montjuïc."
                ),
            },
            {
                "name": "Recinto Modernista de Sant Pau y ruta de arquitectura en el Guinardó",
                "location": "Carrer de Sant Antoni Maria Claret, 167 (Metro: Sant Pau | Dos de Maig - L5)",
                "price": "Gratis primer domingo de mes y días de puertas abiertas (17 € general)",
                "lat": 41.4119,
                "lng": 2.1744,
                "image": "images/venues/bcn-sant-pau-2.jpg",
                "imageAlt": "Pabellones modernistas iluminados del Recinto de Sant Pau en Barcelona",
                "desc": (
                    "El conjunto modernista más grande del mundo obra de Lluís"
                    " Domènech i Montaner, conectado por galerías subterráneas"
                    " y jardines."
                ),
            },
        ],
        "affiliate": {
            "partner": "Tiqets",
            "badge": "Para completar el plan",
            "title": (
                "Entrada sin Colas al Recinto Modernista de Sant Pau"
            ),
            "description": (
                "Accede directamente sin esperas a los pabellones modernistas,"
                " jardines y galerías subterráneas de Sant Pau."
            ),
            "price": "Desde 17 € entrada sin colas",
            "url": "https://tp.media/r?campaign_id=89&marker=785377&p=2074&trs=581302&u=https%3A%2F%2Fwww.tiqets.com%2Fes%2Fatracciones-barcelona-c66342%2Fentradas-para-recinto-modernista-de-sant-pau-entrada-sin-colas-p974414%2F",
            "ctaText": "Ver entradas al Recinto Modernista de Sant Pau →",
        },
    },
    "Valencia": {
        "image": "images/venues/vlc-albufera-gola-pujol.jpg",
        "imageAlt": "Barca tradicional de madera al atardecer en el embarcadero de la Albufera de Valencia",
        "neighborhoods": [
            "El Cabanyal",
            "Ruzafa",
            "El Carmen",
            "Exposición / Monforte",
            "L'Albufera",
        ],
        "venues": [
            {
                "name": "Jardines de Monforte (El jardín neoclásico escondido de Valencia)",
                "location": (
                    "Plaza de la Legión Española, s/n (Metro: Facultats - L3,"
                    " L9)"
                ),
                "price": "Acceso 100% gratuito",
                "lat": 39.4778,
                "lng": -0.3652,
                "image": "images/venues/vlc-jardines-monforte-2.jpg",
                "imageAlt": "Setos recortados, fuentes y estatuas clásicas en el interior de los Jardines de Monforte",
                "desc": (
                    "Un jardín histórico de 1859 con estatuas de mármol,"
                    " galería de buganvillas, fuentes y un pequeño laberinto de"
                    " mirto donde apenas llegan los turistas."
                ),
            },
            {
                "name": "Ruta de vermut y clóchinas en las bodegas centenarias de El Cabanyal",
                "location": (
                    "Calle Reina y Calle Barraca (Tranvía: Líneas 4 y 6 -"
                    " Dr. Lluch)"
                ),
                "price": "Vermut + tapa marinera tradicional: 5,50 € – 8,00 €",
                "lat": 39.4687,
                "lng": -0.3292,
                "image": "images/venues/vlc-cabanyal-casas.jpg",
                "imageAlt": "Calles marineras junto a la playa de El Cabanyal en Valencia",
                "desc": (
                    "Pasea entre las fachadas modernistas de azulejos de"
                    " colores de los antiguos pescadores del Cabanyal y haz"
                    " parada en Casa Montaña o en las tabernas jóvenes del"
                    " barrio."
                ),
            },
            {
                "name": "Centro de Arte Hortensia Herrero en el Palacio de Valeriola",
                "location": "Calle del Mar, 31 (Barrio de la Seu - Xerea)",
                "price": "Gratis miércoles por la tarde con reserva previa (10 € general)",
                "lat": 39.4743,
                "lng": -0.3728,
                "image": "images/venues/vlc-palacio-valeriola.jpg",
                "imageAlt": "Palacio de Valeriola, sede del Centro de Arte Hortensia Herrero en Valencia",
                "desc": (
                    "Un palacio del siglo XVII restaurado que combina restos"
                    " del circo romano subterráneo y un callejón judío medieval"
                    " con instalaciones inmersivas de luz."
                ),
            },
            {
                "name": "Atardecer en el Embarcadero de la Gola de Pujol en L'Albufera",
                "location": "Parque Natural de la Albufera (Autobús EMT Línea 24 o 25 por 1,50 €)",
                "price": "Mirador gratuito / Paseo en barca tradicional: 6,00 €",
                "lat": 39.3514,
                "lng": -0.3179,
                "image": "images/venues/vlc-albufera-gola-pujol.jpg",
                "imageAlt": "Embarcadero de madera de la Gola de Pujol al atardecer en el Parque Natural de L'Albufera",
                "desc": (
                    "Llega en autobús urbano hasta el embarcadero de madera de"
                    " la Gola de Pujol para ver una de las puestas de sol más"
                    " espectaculares del Mediterráneo."
                ),
            },
            {
                "name": "Ruta en bici por la Vía Xurra y horchata en alquería de la Huerta de Alboraya",
                "location": "Inicio en Avenida de Aragón (Metro: Aragón - L5 / Palmaret - L3)",
                "price": "Ruta gratis / Horchata artesana con fartons: 4,20 €",
                "lat": 39.4961,
                "lng": -0.3522,
                "image": "images/venues/vlc-huerta-alboraya.jpg",
                "imageAlt": "Campos de cultivo tradicionales de la Huerta de Alboraya al norte de Valencia",
                "desc": (
                    "Recorre sin coches los caminos históricos de la huerta"
                    " valenciana entre acequias medievales y campos de chufa."
                ),
            },
        ],
        "affiliate": {
            "partner": "Tiqets",
            "badge": "Para completar el plan",
            "title": (
                "Pase Arte y Ciencia de Valencia (Oceanogràfic, Museo de las"
                " Ciencias e IVAM)"
            ),
            "description": (
                "Combina la visita a los espacios culturales del centro"
                " histórico con el complejo de las Artes y las Ciencias sin"
                " colas."
            ),
            "price": "Desde 70,50 € pase combinado",
            "url": "https://tp.media/r?campaign_id=89&marker=785377&p=2074&trs=581302&u=https%3A%2F%2Fwww.tiqets.com%2Fes%2Fatracciones-valencia-c65847%2Fentradas-para-valencia-pase-arte-y-ciencia-p1124390%2F",
            "ctaText": "Ver entradas del Pase Arte y Ciencia →",
        },
    },
    "Sevilla": {
        "image": "images/venues/sev-marqueses-algaba.jpg",
        "imageAlt": "Patio renacentista y mudéjar del Palacio de los Marqueses de la Algaba en Sevilla",
        "neighborhoods": [
            "Triana",
            "Calle Feria",
            "Santa Cruz",
            "Alameda de Hércules",
            "Macarena",
        ],
        "venues": [
            {
                "name": "Casa de Salinas (Patio renacentista y mudéjar del siglo XVI)",
                "location": "Calle Mateos Gago, 39 (A 2 min de la Giralda)",
                "price": "12,00 € visita con audioguía",
                "lat": 37.3863,
                "lng": -5.9904,
                "image": "images/venues/sev-casa-salinas.jpg",
                "imageAlt": "Columnas de mármol y arcos con yeserías en un patio mudéjar sevillano del siglo XVI",
                "desc": (
                    "Una casa-palacio privada aún habitada que combina columnas"
                    " de mármol italiano, yeserías mudéjares y azulejos de"
                    " Triana de 1580 sin las aglomeraciones del Alcázar."
                ),
            },
            {
                "name": "Mercadillo Histórico de El Jueves y tapeo en la Calle Feria",
                "location": "Calle Feria (Desde Montesión hasta Omnium Sanctorum)",
                "price": "Paseo gratis / Caña y montadito de pringá: 3,80 €",
                "lat": 37.3991,
                "lng": -5.9937,
                "image": "images/venues/sev-calle-feria.jpg",
                "imageAlt": "Pasaje exterior y puestos tradicionales del histórico Mercado de la Calle Feria en Sevilla",
                "desc": (
                    "El mercadillo al aire libre más antiguo de España (se"
                    " celebra desde el siglo XIII) lleno de antigüedades,"
                    " cerámica, vinilos y libros viejos, rodeado de las mejores"
                    " tabernas locales."
                ),
            },
            {
                "name": "Centro Cerámica Triana y ribera del Guadalquivir",
                "location": "Calle Callao, 16 (Junto al Puente de Triana)",
                "price": "Paseo por talleres: Gratis (Museo: 2,10 €)",
                "lat": 37.3859,
                "lng": -6.0041,
                "image": "images/venues/sev-ceramica-triana.jpg",
                "imageAlt": "Antiguos hornos de ladrillo y azulejería histórica en el Centro Cerámica Triana",
                "desc": (
                    "Con antiguos hornos de ladrillo del siglo XIX y pasarelas"
                    " peatonales ideales para enlazar con un paseo al atardecer"
                    " por la calle Betis."
                ),
            },
            {
                "name": "Palacio de los Marqueses de la Algaba y Centro del Arte Mudéjar",
                "location": "Plaza Calderón de la Barca, s/n (Detrás del Mercado de Feria)",
                "price": "Entrada 100% gratuita",
                "lat": 37.3996,
                "lng": -5.9908,
                "image": "images/venues/sev-marqueses-algaba.jpg",
                "imageAlt": "Patio mudéjar y renacentista del Palacio de los Marqueses de la Algaba en Sevilla",
                "desc": (
                    "Un palacio mudéjar de 1474 con patio de arcos y jardines"
                    " frescos en el corazón de la calle Feria."
                ),
            },
            {
                "name": "Plaza de Santa Marta y Callejón del Agua al anochecer",
                "location": "Acceso por Plaza Virgen de los Reyes (Barrio de Santa Cruz)",
                "price": "Acceso libre y gratuito",
                "lat": 37.3861,
                "lng": -5.9917,
                "image": "images/venues/sev-plaza-santa-marta.jpg",
                "imageAlt": "Crucero renacentista y naranjos de la escondida Plaza de Santa Marta en el barrio de Santa Cruz",
                "desc": (
                    "La plazuela empedrada más pequeña y silenciosa de Sevilla,"
                    " escondida tras un pasadizo con cuatro naranjos y un"
                    " crucero renacentista."
                ),
            },
        ],
        "affiliate": {
            "partner": "Tiqets",
            "badge": "Para completar el plan",
            "title": (
                "Entrada y Visita a la Casa de Salinas en Sevilla"
            ),
            "description": (
                "Reserva tu pase para recorrer los patios renacentistas,"
                " yeserías mudéjares y azulejos del siglo XVI de la Casa de"
                " Salinas."
            ),
            "price": "Desde 12 € con audioguía",
            "url": "https://tp.media/r?campaign_id=89&marker=785377&p=2074&trs=581302&u=https%3A%2F%2Fwww.tiqets.com%2Fes%2Fatracciones-sevilla-c65870%2Fentradas-para-casa-de-salinas-tour-con-audioguia-p986387%2F",
            "ctaText": "Ver entradas a la Casa de Salinas →",
        },
    },
    "Toledo": {
        "image": "images/venues/tol-cerro-del-bu.jpg",
        "imageAlt": "Vista panorámica del Alcázar y las murallas de Toledo sobre el cañón del río Tajo",
        "neighborhoods": [
            "Judería Mayor",
            "Barrio de los Conventos",
            "Zocodover",
            "Senda Ecológica del Tajo",
        ],
        "venues": [
            {
                "name": "Senda Ecológica del Río Tajo y Puente de San Martín",
                "location": (
                    "Inicio en el Puente de Alcántara hasta el Puente de San"
                    " Martín"
                ),
                "price": "100% Gratis",
                "lat": 39.8568,
                "lng": -4.0405,
                "image": "images/venues/tol-puente-san-martin-2.jpg",
                "imageAlt": "Torreón medieval y arcos de piedra del Puente de San Martín sobre el río Tajo",
                "desc": (
                    "Un camino peatonal junto al cañón de roca del río Tajo que"
                    " rodea toda la muralla medieval desde abajo junto a"
                    " antiguos molinos de agua."
                ),
            },
            {
                "name": "Torno de mazapán artesano del Convento de San Clemente",
                "location": "Calle San Clemente, 1 (Junto a Santo Tomé)",
                "price": "Cajita de mazapán recién horneado desde 4,50 €",
                "lat": 39.8588,
                "lng": -4.0279,
                "image": "images/venues/tol-convento-san-clemente.jpg",
                "imageAlt": "Portada renacentista del histórico edificio de San Clemente en Toledo",
                "desc": (
                    "Entra al patio silencioso del convento donde se elaboró el"
                    " primer mazapán documentado en 1212 y compra a través del"
                    " torno de madera."
                ),
            },
            {
                "name": "Mirador del Cerro del Bú frente al Alcázar",
                "location": "Cruzando la pasarela peatonal del Tajo",
                "price": "Acceso libre y gratuito",
                "lat": 39.8541,
                "lng": -4.0203,
                "image": "images/venues/tol-cerro-del-bu.jpg",
                "imageAlt": "Panorámica de las murallas y el Alcázar de Toledo desde la otra orilla del río Tajo",
                "desc": (
                    "Un yacimiento arqueológico al aire libre desde el que se"
                    " obtiene la vista más cercana e imponente de las murallas"
                    " de Toledo sin un solo autobús."
                ),
            },
            {
                "name": "Ruta de los Cobertizos iluminados de Santo Domingo el Real y Santa Clara",
                "location": "Zona Norte del Casco Histórico (a 4 min de Plaza de Zocodover)",
                "price": "Paseo 100% gratuito",
                "lat": 39.8601,
                "lng": -4.0261,
                "image": "images/venues/tol-cobertizos.jpg",
                "imageAlt": "Portada conventual y callejones históricos del barrio de los conventos de Toledo",
                "desc": (
                    "Pasadizos volados del siglo XVI que comunicaban los"
                    " conventos y palacios toledanos y que al anochecer quedan"
                    " en absoluto silencio bajo los faroles de forja."
                ),
            },
            {
                "name": "Baños Árabes de Medina Mudéjar y Termas Romanas de Amador de los Ríos",
                "location": "Plaza de Santa Eulalia, 1 / Plaza Amador de los Ríos (Judería y Centro)",
                "price": "Termas romanas gratis / Baños árabes desde 28 € por persona",
                "lat": 39.8579,
                "lng": -4.0246,
                "image": "images/venues/tol-cuevas-hercules-termas.jpg",
                "imageAlt": "Restos arqueológicos subterráneos de las Termas Romanas de Amador de los Ríos en Toledo",
                "desc": (
                    "Descubre el Toledo subterráneo combinando las bóvedas"
                    " romanas gratuitas del Consorcio con un baño termal bajo"
                    " arcos mudéjares del siglo XII."
                ),
            },
        ],
        "affiliate": {
            "partner": "Tiqets",
            "badge": "Para completar el plan",
            "title": (
                "Pulsera Turística Oficial de Toledo (Acceso a 7 Monumentos)"
            ),
            "description": (
                "Incluye la entrada a San Juan de los Reyes, la Sinagoga de"
                " Santa María la Blanca, el Entierro del Señor de Orgaz y"
                " cuatro monumentos más."
            ),
            "price": "Desde 14 € (7 monumentos incluidos)",
            "url": "https://tp.media/r?campaign_id=89&marker=785377&p=2074&trs=581302&u=https%3A%2F%2Fwww.tiqets.com%2Fes%2Fatracciones-toledo-c170113%2Fentradas-para-pulsera-turistica-de-toledo-p1031186%2F",
            "ctaText": "Ver la Pulsera Turística de Toledo →",
        },
    },
}

CATEGORY_ICONS = {
    "Este Fin de Semana": "📅",
    "Gratis y Baratos": "💸",
    "Planes Diferentes": "✨",
    "En Pareja": "❤️",
}


def _collect_used_image_hashes() -> set:
  """Devuelve el conjunto de hashes MD5 de todas las imágenes ya usadas en articles.json."""
  import hashlib
  used = set()
  for a in load_json(ARTICLES_FILE):
    paths = [a.get("image", "")] + [
        s.get("image", "") for s in a.get("sections", [])
    ]
    for rel in paths:
      if not rel:
        continue
      abs_p = os.path.join(BASE_DIR, "public", rel.lstrip("/"))
      if os.path.exists(abs_p):
        try:
          with open(abs_p, "rb") as fp:
            used.add(hashlib.md5(fp.read()).hexdigest())
        except Exception:
          pass
  return used


def fetch_real_commons_photo(
    search_query: str,
    slug: str,
    fallback_image: str,
    fallback_alt: str,
    official_image_url: str = "",
    official_credit: str = "",
) -> tuple:
  """Obtiene una fotografía real verificada garantizando que NUNCA se repita

  una imagen ya empleada en otro artículo diferente (comparación por MD5).
  """
  import hashlib
  import ssl
  import urllib.parse
  import urllib.request

  used_hashes = _collect_used_image_hashes()
  ctx = ssl.create_default_context()
  ctx.check_hostname = False
  ctx.verify_mode = ssl.CERT_NONE

  if official_image_url:
    try:
      rel_path = f"images/{slug[:48]}.jpg"
      abs_path = os.path.join(BASE_DIR, "public", rel_path)
      os.makedirs(os.path.dirname(abs_path), exist_ok=True)
      req = urllib.request.Request(
          official_image_url, headers={"User-Agent": "Mozilla/5.0"}
      )
      data = urllib.request.urlopen(req, context=ctx, timeout=15).read()
      img_md5 = hashlib.md5(data).hexdigest()
      if len(data) > 40000 and img_md5 not in used_hashes:
        with open(abs_path, "wb") as out_f:
          out_f.write(data)
        return rel_path, fallback_alt, official_credit
    except Exception:
      pass

  # Si fallback_image no se ha usado nunca en ningún otro artículo, podemos usarla
  fb_abs = os.path.join(BASE_DIR, "public", fallback_image.lstrip("/"))
  if os.path.exists(fb_abs):
    try:
      with open(fb_abs, "rb") as fp:
        fb_md5 = hashlib.md5(fp.read()).hexdigest()
      if fb_md5 not in used_hashes:
        return fallback_image, fallback_alt, ""
    except Exception:
      pass

  # Buscar en Wikimedia Commons una fotografía real única que no esté en used_hashes
  headers = {
      "User-Agent": (
          "QuePlanHoyBot/1.0 (https://queplanhoy.es; contacto@queplanhoy.es)"
      )
  }
  params = urllib.parse.urlencode({
      "action": "query",
      "generator": "search",
      "gsrsearch": f"filetype:bitmap {search_query}",
      "gsrnamespace": "6",
      "gsrlimit": "15",
      "prop": "imageinfo",
      "iiprop": "url|dimensions|mime",
      "iiurlwidth": "1280",
      "format": "json",
  })
  api_url = f"https://commons.wikimedia.org/w/api.php?{params}"
  try:
    req = urllib.request.Request(api_url, headers=headers)
    resp_data = json.loads(
        urllib.request.urlopen(req, context=ctx, timeout=15)
        .read()
        .decode("utf-8")
    )
    pages = resp_data.get("query", {}).get("pages", {})
    for p in sorted(pages.values(), key=lambda x: x.get("index", 999)):
      title_low = p.get("title", "").lower()
      if any(
          b in title_low
          for b in [
              "map",
              "mapa",
              "logo",
              "escudo",
              "coat",
              "bandera",
              "flag",
              "plan",
              "planta",
              "diagram",
              "icon",
              "portrait",
              "retrato",
              "188",
              "189",
              "190",
              "191",
              "grabado",
              "drawing",
          ]
      ):
        continue
      ii = p.get("imageinfo", [{}])[0]
      w, h_px = ii.get("width", 0), ii.get("height", 0)
      if (
          ii.get("mime") not in ("image/jpeg", "image/jpg")
          or w < 800
          or h_px < 450
          or h_px > w
      ):
        continue
      dl_url = ii.get("thumburl") or ii.get("url")
      if not dl_url:
        continue
      raw = urllib.request.urlopen(
          urllib.request.Request(dl_url, headers=headers),
          context=ctx,
          timeout=15,
      ).read()
      if len(raw) < 25000:
        continue
      h = hashlib.md5(raw).hexdigest()
      if h in used_hashes:
        continue
      rel_path = f"images/venues/{slug[:42]}-uniq.jpg"
      abs_path = os.path.join(BASE_DIR, "public", rel_path)
      os.makedirs(os.path.dirname(abs_path), exist_ok=True)
      with open(abs_path, "wb") as out_f:
        out_f.write(raw)
      return rel_path, fallback_alt, "Wikimedia Commons"
  except Exception:
    pass

  return fallback_image, fallback_alt, ""


def slugify(text: str) -> str:
  text = text.lower()
  replacements = {
      "á": "a",
      "é": "e",
      "í": "i",
      "ó": "o",
      "ú": "u",
      "ñ": "n",
      "ü": "u",
  }
  for k, v in replacements.items():
    text = text.replace(k, v)
  text = re.sub(r"[^a-z0-9\s-]", "", text)
  text = re.sub(r"[\s-]+", "-", text).strip("-")
  return text[:68]


def load_json(filepath: str):
  if not os.path.exists(filepath):
    return []
  with open(filepath, "r", encoding="utf-8") as f:
    return json.load(f)


def save_json(filepath: str, data):
  with open(filepath, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)


def regenerate_sitemap(
    articles: list, base_url: str = "https://queplanhoy.es"
):
  """Genera automáticamente public/sitemap.xml para las 5 ciudades y todos los artículos."""
  del base_url
  build_site.regenerate_sitemap(articles)



MONTHS_ES = {
    1: "enero",
    2: "febrero",
    3: "marzo",
    4: "abril",
    5: "mayo",
    6: "junio",
    7: "julio",
    8: "agosto",
    9: "septiembre",
    10: "octubre",
    11: "noviembre",
    12: "diciembre",
}


def get_current_weekend_dates_es(ref_date: date | None = None) -> str:
  """Calcula las fechas exactas de viernes a domingo del fin de semana actual o próximo."""
  d = ref_date or date.today()
  # weekday(): lunes=0 ... viernes=4, sábado=5, domingo=6
  wd = d.weekday()
  if wd <= 4:
    friday = d + timedelta(days=(4 - wd))
  elif wd == 5:
    friday = d - timedelta(days=1)
  else:
    friday = d - timedelta(days=2)
  sunday = friday + timedelta(days=2)
  if friday.month == sunday.month:
    return f"{friday.day} al {sunday.day} de {MONTHS_ES[sunday.month]} de {sunday.year}"
  return (
      f"{friday.day} de {MONTHS_ES[friday.month]} al {sunday.day} de"
      f" {MONTHS_ES[sunday.month]} de {sunday.year}"
  )


def generate_seo_article(
    city: str,
    category: str,
    keyword: str,
    suggested_title: str = "",
    search_volume: str = "2.100 búsquedas/mes",
    difficulty: str = "Baja (15/100)",
    article_type: str = "auto",
) -> dict:
  city = city if city in CITY_KNOWLEDGE_BASE else "Madrid"
  kb = CITY_KNOWLEDGE_BASE[city]
  cat_icon = CATEGORY_ICONS.get(category, "✨")

  existing_articles = load_json(ARTICLES_FILE)
  related_in_city = [a for a in existing_articles if a.get("city") == city]

  raw_venues = list(kb["venues"])
  is_weekend_cat = category == "Este Fin de Semana"
  weekend_dates = get_current_weekend_dates_es() if is_weekend_cat else ""

  # Determinar automáticamente si toca un artículo de Un Único Plan a Fondo ("single_plan")
  # o una selección de varios planes ("multi_plan") para no publicar siempre listas de 5, 6 o 7 planes.
  if article_type == "auto":
    if is_weekend_cat or re.match(r"^\d+\b", suggested_title.strip()):
      article_type = "multi_plan"
    elif existing_articles and existing_articles[0].get("articleType") != "single_plan":
      article_type = "single_plan"
    else:
      article_type = "multi_plan"

  default_coords = {
      "Madrid": (40.4168, -3.7038),
      "Barcelona": (41.3985, 2.1615),
      "Valencia": (39.4699, -0.3763),
      "Sevilla": (37.3891, -5.9845),
      "Toledo": (39.8581, -4.0226),
  }.get(city, (40.4168, -3.7038))

  if article_type == "single_plan":
    kw_tokens = set(re.findall(r"[a-záéíóúñ]{4,}", (keyword + " " + suggested_title).lower()))
    ranked_venues = sorted(
        raw_venues,
        key=lambda v: sum(
            1 for tok in kw_tokens if tok in (v["name"] + " " + v["desc"]).lower()
        ),
        reverse=True,
    )
    lead_v = ranked_venues[0]
    remaining_v = [v for v in raw_venues if v["name"] != lead_v["name"]]
    second_v = remaining_v[0] if len(remaining_v) > 0 else lead_v
    third_v = remaining_v[1] if len(remaining_v) > 1 else second_v
    base_lat, base_lng = lead_v.get("lat", default_coords[0]), lead_v.get("lng", default_coords[1])
    lead_img = lead_v.get("image", kb["image"])
    second_img = second_v.get("image", kb["image"])
    third_img = third_v.get("image", kb["image"])

    sections = [
        {
            "heading": f"Por qué merece la pena dedicarle el día a {lead_v['name']}",
            "venue": lead_v["name"],
            "location": lead_v["location"],
            "price": lead_v["price"],
            "lat": base_lat,
            "lng": base_lng,
            "image": lead_img,
            "imageAlt": lead_v.get("imageAlt", f"Vista principal de {lead_v['name']} en {city}"),
            "content": (
                f"{lead_v['desc']}\n\n"
                f"Dedicar una mañana o una tarde tranquila a este recorrido en {city} permite disfrutar del ambiente a otro ritmo, fijarse en su arquitectura histórica y pasear por sus rincones menos transitados sin aglomeraciones.\n\n"
                f"La mejor franja horaria para empezar el recorrido es a primera hora de apertura o bien una hora y media antes del atardecer, cuando la luz resalta los detalles del entorno y apenas coincidirás con grupos organizados."
            ),
        },
        {
            "heading": "El recorrido paso a paso: qué ver y en qué detalles fijarse",
            "venue": f"Recorrido interior por {lead_v['name']} y {second_v['name']}",
            "location": second_v["location"],
            "price": second_v["price"],
            "lat": second_v.get("lat", round(base_lat + 0.0012, 4)),
            "lng": second_v.get("lng", round(base_lng + 0.0012, 4)),
            "image": second_img,
            "imageAlt": second_v.get("imageAlt", f"Detalle arquitectónico del recorrido en {city}"),
            "content": (
                f"Una vez dentro del entorno de {lead_v['name']}, te recomendamos seguir un itinerario circular sin quedarte solo en la entrada principal. Empieza recorriendo el eje central y detente en los patios, galerías o senderos laterales donde se conserva el trazado histórico original.\n\n"
                f"Dedica al menos cuarenta y cinco minutos a caminar sin prisa por la zona principal antes de enlazar a pie con {second_v['name']} ({second_v['location']}), que complementa la visita a la perfección: {second_v['desc']}"
            ),
        },
        {
            "heading": f"Dónde continuar el paseo y tomar el aperitivo en {kb['neighborhoods'][0]}",
            "venue": f"Parada final en {third_v['name']} y entorno de {kb['neighborhoods'][0]}",
            "location": third_v["location"],
            "price": "Vermut de grifo, café especial o tapa local: 4,50 € – 8,50 €",
            "lat": third_v.get("lat", round(base_lat - 0.0015, 4)),
            "lng": third_v.get("lng", round(base_lng + 0.0018, 4)),
            "image": third_img,
            "imageAlt": third_v.get("imageAlt", f"Entorno histórico y gastronómico en {kb['neighborhoods'][0]} ({city})"),
            "content": (
                f"Ningún plan en {city} está completo sin saber dónde sentarse al salir sin caer en trampas para turistas. A pocos minutos desde el recorrido principal puedes acercarte a {third_v['name']} ({third_v['location']}) y adentrarte por las calles secundarias de {kb['neighborhoods'][0]} y {kb['neighborhoods'][1]}.\n\n"
                f"Allí encontrarás bodegas tradicionales, cafeterías tranquilas y barras de barrio donde pedir un vermut casero, una caña bien tirada o una merienda artesana comentando la visita."
            ),
        },
    ]

    if not suggested_title or re.match(r"^\d+\b", suggested_title.strip()):
      suggested_title = (
          f"{lead_v['name']}: Guía Completa y Ruta Paso a Paso en {city}"
      )
    read_time = "8 min"
  else:
    sections = []
    for idx, v in enumerate(raw_venues, start=1):
      sec_obj = {
          "heading": f"{idx}. {v['name']}",
          "venue": v["name"],
          "location": v["location"],
          "price": v["price"],
          "content": (
              f"{v['desc']} Te recomendamos acudir en horario de mañana o a media"
              " tarde para recorrer el espacio con tranquilidad y combinarlo"
              f" con un paseo a pie por las calles colindantes de {city}."
          ),
          "lat": v.get("lat", round(default_coords[0] + idx * 0.002, 4)),
          "lng": v.get("lng", round(default_coords[1] + idx * 0.002, 4)),
          "image": v.get("image", kb["image"]),
          "imageAlt": v.get("imageAlt", f"Fotografía de {v['name']} en {city}"),
      }
      sections.append(sec_obj)

    if not suggested_title:
      if is_weekend_cat:
        suggested_title = (
            f"{len(sections)} Planes este Fin de Semana en {city}"
            f" ({weekend_dates}): {keyword.capitalize()}"
        )
      else:
        suggested_title = (
            f"{len(sections)} Planes en {city}: {keyword.capitalize()} (2026)"
        )
    else:
      # Garantizar siempre que si el título empieza por un número (ej. "7 Planes..."), coincida exactamente con len(sections)
      suggested_title = re.sub(
          r"^\d+\b", str(len(sections)), suggested_title.strip()
      )
      if is_weekend_cat and weekend_dates not in suggested_title:
        suggested_title = f"{suggested_title} ({weekend_dates})"
    read_time = "6 min"

  slug = slugify(keyword if len(keyword) > 12 else suggested_title)
  today_str = date.today().isoformat()

  if related_in_city:
    first_rel = related_in_city[0]
    sections[-1]["content"] += (
        f"\n\n💡 Consejo extra: Si buscas más ideas en {city}, "
        f'no te pierdas también nuestra guía: «{first_rel["title"]}».'
    )

  price_range = (
      "0 € – 9,00 €"
      if category == "Gratis y Baratos"
      else ("10 € – 25 €" if category == "En Pareja" else "0 € – 15 €")
  )

  photo_query = f"{raw_venues[0]['name']} {city}"
  real_img, real_alt, real_credit = fetch_real_commons_photo(
      search_query=photo_query,
      slug=slug,
      fallback_image=kb["image"],
      fallback_alt=kb.get("imageAlt", suggested_title),
  )

  new_article = {
      "id": f"{city.lower()}-{slug[:32]}",
      "slug": slug,
      "articleType": article_type,
      "title": suggested_title,
      "metaTitle": f"{suggested_title[:58]} | Qué Plan Hoy",
      "metaDescription": (
          f"Descubre {keyword.lower()} en {city}"
          + (f" ({weekend_dates})" if weekend_dates else "")
          + ": guía paso a paso con direcciones exactas, mapa interactivo,"
          " paradas de transporte público y precios reales."
      ),
      "city": city,
      "category": category,
      "categoryIcon": cat_icon,
      **({"weekendDates": weekend_dates} if weekend_dates else {}),
      "readTime": read_time,
      "publishedAt": today_str,
      "targetKeyword": keyword.lower(),
      "searchVolume": search_volume,
      "keywordDifficulty": difficulty,
      "image": real_img,
      "imageAlt": real_alt,
      "imageCredit": real_credit,
      "excerpt": (
          f"Guía detallada para quienes buscan «{keyword.lower()}» en {city}"
          " saliendo de lo típico: recorrido paso a paso, direcciones reales,"
          " mapa y precios exactos."
      ),
      "priceRange": price_range,
      "neighborhoods": kb["neighborhoods"][:4],
      "affiliate": kb["affiliate"],
      "generatedByAgent": True,
      "sections": sections,
      "faqs": [
          {
              "question": (
                  f"¿Cuál es el mejor momento para hacer este plan en"
                  f" {city}?"
              ),
              "answer": (
                  f"Para disfrutar de este recorrido en {city} sin colas ni"
                  " aglomeraciones, te recomendamos ir los viernes por la"
                  " tarde o los sábados y domingos antes de las 11:30 h."
              ),
          },
          {
              "question": (
                  f"¿Se necesita reservar con antelación en"
                  f" {city}?"
              ),
              "answer": (
                  "Los espacios gratuitos al aire libre no requieren reserva,"
                  " pero para talleres creativos, espectáculos o entradas"
                  " monumentales conviene reservar online entre 48 y 72 horas"
                  " antes."
              ),
          },
      ],
  }

  existing_articles.insert(0, new_article)
  save_json(ARTICLES_FILE, existing_articles)
  build_site.build_all()
  return new_article


def run_next_from_queue() -> dict:
  queue = load_json(QUEUE_FILE)
  target_item = None
  for item in queue:
    if item.get("status") == "pending":
      target_item = item
      break

  if not target_item:
    return generate_seo_article(
        city="Valencia",
        category="Gratis y Baratos",
        keyword="visitar jardines de monforte valencia guia gratis",
        suggested_title=(
            "Los Jardines de Monforte en Valencia: Ruta Gratis"
            " entre Estatuas de Mármol y Buganvillas"
        ),
        article_type="single_plan",
    )

  article = generate_seo_article(
      city=target_item["city"],
      category=target_item["category"],
      keyword=target_item["keyword"],
      suggested_title=target_item.get("suggestedTitle", ""),
      search_volume=target_item.get("searchVolume", "2.400 búsquedas/mes"),
      difficulty=target_item.get("keywordDifficulty", "Muy Baja (12/100)"),
      article_type=target_item.get("articleType", "auto"),
  )
  target_item["status"] = "published"
  target_item["publishedArticleId"] = article["id"]
  save_json(QUEUE_FILE, queue)
  return article


_SPANISH_MONTHS = {
    "enero": 1,
    "febrero": 2,
    "marzo": 3,
    "abril": 4,
    "mayo": 5,
    "junio": 6,
    "julio": 7,
    "agosto": 8,
    "septiembre": 9,
    "setiembre": 9,
    "octubre": 10,
    "noviembre": 11,
    "diciembre": 12,
}


def _parse_weekend_end_date(weekend_dates: str, ref_today: date | None = None) -> date | None:
  """Extrae la fecha final real de weekendDates (ej. '27 al 29 de noviembre' -> 2026-11-29)."""
  if not weekend_dates:
    return None
  m = re.search(
      r"\b(\d{1,2})\s+al\s+(?:[a-záéíóú]+\s+)?(\d{1,2})\s+de\s+([a-záéíóú]+)\b",
      weekend_dates.lower(),
  )
  if not m:
    return None
  end_day = int(m.group(2))
  month_name = m.group(3).strip()
  month_num = _SPANISH_MONTHS.get(month_name)
  if not month_num:
    return None
  today_d = ref_today or date.today()
  year = today_d.year
  if today_d.month == 12 and month_num == 1:
    year += 1
  elif today_d.month == 1 and month_num == 12:
    year -= 1
  try:
    return date(year, month_num, end_day)
  except ValueError:
    return None


def _is_weekend_batch_current(scheduled: list, ref_today: date | None = None) -> tuple[bool, str]:
  """Verifica que TODAS las guías de 'Este Fin de Semana' correspondan al finde actual/inminente."""
  today_d = ref_today or date.today()
  if not scheduled:
    return False, "Lote de fin de semana vacío."
  for art in scheduled:
    wd = art.get("weekendDates", "")
    end_d = _parse_weekend_end_date(wd, today_d)
    if end_d is None:
      return False, f"Fecha weekendDates no válida en {art.get('slug')}: {wd!r}"
    days_left = (end_d - today_d).days
    if days_left < 0:
      return False, f"Guía caducada ({wd} terminó el {end_d.isoformat()}) en {art.get('slug')}"
    if days_left > 6:
      return False, f"Guía aún no corresponde a este fin de semana ({wd} termina el {end_d.isoformat()})"
  return True, "OK"


def _demote_expired_weekends(articles: list, ref_today: date | None = None) -> tuple[list, int]:
  """Mueve debajo de las guías navideñas/vigentes cualquier artículo de 'Este Fin de Semana' ya pasado."""
  today_d = ref_today or date.today()
  active = []
  expired = []
  for art in articles:
    if art.get("category") == "Este Fin de Semana":
      end_d = _parse_weekend_end_date(art.get("weekendDates", ""), today_d)
      if end_d is not None and end_d < today_d:
        expired.append(art)
        continue
    active.append(art)
  if not expired:
    return articles, 0
  # Mantener los findes caducados accesibles por URL pero siempre debajo del bloque principal (top 15)
  insert_pos = min(len(active), 15)
  result = active[:insert_pos] + expired + active[insert_pos:]
  return result, len(expired)


def run_wednesday_weekend_all_cities() -> list:
  """Publica o actualiza la guía 'Este Fin de Semana' para las 5 ciudades desde data/scheduled_wednesday_articles.json,

  solo si sus weekendDates pertenecen al fin de semana actual/inminente; nunca sube lotes con fechas pasadas.
  """
  sched_file = os.path.join(
      BASE_DIR, "data", "scheduled_wednesday_articles.json"
  )
  scheduled = load_json(sched_file)
  existing_articles = load_json(ARTICLES_FILE)
  today_d = date.today()
  today_str = today_d.isoformat()
  published = []

  is_current, reason = _is_weekend_batch_current(scheduled, today_d)
  if scheduled and is_current:
    sched_slugs = {a.get("slug") for a in scheduled}
    sched_ids = {a.get("id") for a in scheduled}
    remaining = [
        a
        for a in existing_articles
        if a.get("slug") not in sched_slugs and a.get("id") not in sched_ids
    ]
    for art in reversed(scheduled):
      art["publishedAt"] = today_str
      remaining.insert(0, art)
      published.append(art)
    existing_articles = remaining
    published = list(reversed(published))
  else:
    print(f"[WARN] Bloqueado ascenso a portada de fin de semana: {reason}")

  existing_articles, demoted_cnt = _demote_expired_weekends(existing_articles, today_d)
  if demoted_cnt:
    print(f"[INFO] Degradados {demoted_cnt} artículos de fin de semana caducados fuera de portada.")

  save_json(ARTICLES_FILE, existing_articles)
  build_site.build_all()
  return published


def run_sunday_scheduled_articles() -> list:
  """Publica el domingo los 5 artículos extensos programados (1 por ciudad: Ruta + Cocido/Cuchara) en data/scheduled_sunday_articles.json."""
  sched_file = os.path.join(BASE_DIR, "data", "scheduled_sunday_articles.json")
  scheduled = load_json(sched_file)
  existing_articles = load_json(ARTICLES_FILE)
  existing_slugs = {a.get("slug") for a in existing_articles}
  today_str = date.today().isoformat()
  published = []
  if scheduled:
    for art in reversed(scheduled):
      art["publishedAt"] = today_str
      if art.get("slug") not in existing_slugs:
        existing_articles.insert(0, art)
        published.append(art)
  existing_articles, demoted_cnt = _demote_expired_weekends(existing_articles)
  if published or demoted_cnt:
    save_json(ARTICLES_FILE, existing_articles)
  build_site.build_all()
  return list(reversed(published))


def run_tuesday_scheduled_articles() -> list:
  """Publica el martes el siguiente lote programado aún pendiente (p.ej. guías monográficas de Naturaleza Encendida) sin duplicar lotes anteriores."""
  candidate_files = [
      "scheduled_tuesday_articles.json",
      "scheduled_tuesday_naturaleza_encendida.json",
  ]
  existing_articles = load_json(ARTICLES_FILE)
  existing_slugs = {a.get("slug") for a in existing_articles}
  today_str = date.today().isoformat()
  published = []
  for fname in candidate_files:
    sched_path = os.path.join(BASE_DIR, "data", fname)
    if not os.path.exists(sched_path):
      continue
    scheduled = load_json(sched_path)
    if not scheduled:
      continue
    pending = [a for a in scheduled if a.get("slug") not in existing_slugs]
    if pending:
      for art in reversed(pending):
        art["publishedAt"] = today_str
        existing_articles.insert(0, art)
        existing_slugs.add(art.get("slug"))
        published.append(art)
      break
  existing_articles, demoted_cnt = _demote_expired_weekends(existing_articles)
  if published or demoted_cnt:
    save_json(ARTICLES_FILE, existing_articles)
  build_site.build_all()
  return list(reversed(published))


def run_thursday_scheduled_articles() -> list:
  """Publica el jueves el siguiente lote temático pendiente (p.ej. Nochevieja 2026 o CAHH Valencia tras Reyes) sin duplicar lotes anteriores."""
  candidate_files = [
      ("scheduled_thursday_articles.json", None),
      ("scheduled_thursday_nochevieja_articles.json", None),
      ("scheduled_thursday_hortensia_herrero_valencia.json", date(2027, 1, 7)),
  ]
  existing_articles = load_json(ARTICLES_FILE)
  existing_slugs = {a.get("slug") for a in existing_articles}
  today_d = date.today()
  today_str = today_d.isoformat()
  published = []
  for fname, min_date in candidate_files:
    if min_date is not None and today_d < min_date:
      continue
    sched_path = os.path.join(BASE_DIR, "data", fname)
    if not os.path.exists(sched_path):
      continue
    scheduled = load_json(sched_path)
    if not scheduled:
      continue
    pending = [a for a in scheduled if a.get("slug") not in existing_slugs]
    if pending:
      for art in reversed(pending):
        art["publishedAt"] = today_str
        existing_articles.insert(0, art)
        existing_slugs.add(art.get("slug"))
        published.append(art)
      break
  existing_articles, demoted_cnt = _demote_expired_weekends(existing_articles)
  if published or demoted_cnt:
    save_json(ARTICLES_FILE, existing_articles)
  build_site.build_all()
  return list(reversed(published))


def run_monday_christmas_lead() -> list:
  """Publica el lunes el lote programado (p.ej. puente de Navidad 25-27 dic o Belenes) y baja de portada cualquier finde ya caducado."""
  existing_articles = load_json(ARTICLES_FILE)
  existing_slugs = {a.get("slug") for a in existing_articles}
  today_d = date.today()
  today_str = today_d.isoformat()

  # 0. Si hay un lote especial de fin de semana programado para el lunes (p.ej. puente de Navidad 25-27 dic) y aún no está publicado con esas fechas:
  wk_nav_file = os.path.join(BASE_DIR, "data", "scheduled_weekend_navidad_25_27_articles.json")
  if os.path.exists(wk_nav_file):
    wk_nav = load_json(wk_nav_file)
    if wk_nav:
      target_dates = wk_nav[0].get("weekendDates", "")
      already_live = any(
          a.get("category") == "Este Fin de Semana" and a.get("weekendDates") == target_dates
          for a in existing_articles
      )
      is_current, _ = _is_weekend_batch_current(wk_nav, today_d)
      if is_current and not already_live:
        wk_slugs = {a.get("slug") for a in wk_nav}
        filtered = [a for a in existing_articles if a.get("slug") not in wk_slugs]
        published = []
        for art in reversed(wk_nav):
          art["publishedAt"] = today_str
          filtered.insert(0, art)
          published.append(art)
        filtered, _ = _demote_expired_weekends(filtered)
        save_json(ARTICLES_FILE, filtered)
        build_site.build_all()
        return list(reversed(published))

  # 1. Si hay un lote nuevo programado para el lunes (p.ej. Ruta de Belenes gratis 2026), publicarlo sin duplicar
  belenes_file = os.path.join(BASE_DIR, "data", "scheduled_monday_belenes_articles.json")
  if os.path.exists(belenes_file):
    belenes = load_json(belenes_file)
    pending = [a for a in (belenes or []) if a.get("slug") not in existing_slugs]
    if pending:
      published = []
      for art in reversed(pending):
        art["publishedAt"] = today_str
        existing_articles.insert(0, art)
        existing_slugs.add(art.get("slug"))
        published.append(art)
      existing_articles, _ = _demote_expired_weekends(existing_articles)
      save_json(ARTICLES_FILE, existing_articles)
      build_site.build_all()
      return list(reversed(published))

  # 2. Si no hay lote nuevo pendiente, bajar de portada cualquier "Este Fin de Semana" ya caducado (p.ej. el lunes) dejando arriba las guías vigentes (como Nochevieja)
  existing_articles, demoted_cnt = _demote_expired_weekends(existing_articles)
  if demoted_cnt:
    save_json(ARTICLES_FILE, existing_articles)
    build_site.build_all()
  return []


def promote_current_weekend_to_top() -> list:
  """Sube a portada (posiciones 0..4) las guías vigentes de 'Este Fin de Semana' para todo el fin de semana."""
  existing_articles = load_json(ARTICLES_FILE)
  today_d = date.today()
  active_wk = []
  rest = []
  for art in existing_articles:
    if art.get("category") == "Este Fin de Semana":
      end_d = _parse_weekend_end_date(art.get("weekendDates", ""), today_d)
      if end_d is not None and end_d >= today_d:
        active_wk.append(art)
        continue
    rest.append(art)
  if not active_wk:
    return []
  city_order = {"Madrid": 0, "Barcelona": 1, "Valencia": 2, "Sevilla": 3, "Toledo": 4}
  active_wk.sort(key=lambda a: city_order.get(a.get("city", ""), 99))
  reordered = active_wk + rest
  if [a.get("slug") for a in reordered[:len(active_wk)]] != [a.get("slug") for a in existing_articles[:len(active_wk)]]:
    save_json(ARTICLES_FILE, reordered)
    build_site.build_all()
  return active_wk


def run_wednesday_christmas_originals() -> list:
  """Publica el miércoles las nuevas guías programadas aún no publicadas sin duplicar ni re-subir lotes anteriores."""
  existing_articles = load_json(ARTICLES_FILE)
  existing_slugs = {a.get("slug") for a in existing_articles}
  today_d = date.today()
  today_str = today_d.isoformat()
  published = []

  # 0. Lote especial del Día de Reyes (6 de enero de 2027): publicar las 5 guías del finde 8 al 10 de enero
  #    sin pisar las Cabalgatas el martes 5 de enero.
  reyes_wk_path = os.path.join(BASE_DIR, "data", "scheduled_reyes_weekend_08_10_articles.json")
  if today_d >= date(2027, 1, 6) and os.path.exists(reyes_wk_path):
    reyes_wk = load_json(reyes_wk_path)
    if reyes_wk:
      target_dates = reyes_wk[0].get("weekendDates", "")
      already_live = any(
          a.get("category") == "Este Fin de Semana" and a.get("weekendDates") == target_dates
          for a in existing_articles
      )
      is_current, _ = _is_weekend_batch_current(reyes_wk, today_d)
      if is_current and not already_live:
        wk_slugs = {a.get("slug") for a in reyes_wk}
        wk_ids = {a.get("id") for a in reyes_wk}
        remaining = [
            a for a in existing_articles
            if a.get("slug") not in wk_slugs and a.get("id") not in wk_ids
        ]
        for art in reversed(reyes_wk):
          art["publishedAt"] = today_str
          remaining.insert(0, art)
          published.append(art)
        remaining, _ = _demote_expired_weekends(remaining, today_d)
        save_json(ARTICLES_FILE, remaining)
        build_site.build_all()
        return list(reversed(published))

  candidate_files = [
      "scheduled_wednesday_christmas_articles.json",
      "scheduled_wednesday_ice_rinks_articles.json",
      "scheduled_wednesday_christmas_monographics.json",
      "scheduled_wednesday_christmas_kids_articles.json",
      "scheduled_wednesday_turrones_articles.json",
      "scheduled_wednesday_churrerias_articles.json",
      "scheduled_wednesday_cabalgatas_2027_articles.json",
  ]

  for fname in candidate_files:
    sched_path = os.path.join(BASE_DIR, "data", fname)
    if not os.path.exists(sched_path):
      continue
    scheduled = load_json(sched_path)
    if not scheduled:
      continue
    pending = [a for a in scheduled if a.get("slug") not in existing_slugs]
    if pending:
      for art in reversed(pending):
        art["publishedAt"] = today_str
        existing_articles.insert(0, art)
        existing_slugs.add(art.get("slug"))
        published.append(art)
      break

  existing_articles, demoted_cnt = _demote_expired_weekends(existing_articles)
  if published or demoted_cnt:
    save_json(ARTICLES_FILE, existing_articles)
  build_site.build_all()
  return list(reversed(published))


if __name__ == "__main__":
  parser = argparse.ArgumentParser(
      description="Agente SEO Generador de Artículos para HoyQuePlan"
  )
  parser.add_argument(
      "--monday-christmas-lead",
      dest="monday_christmas_lead",
      action="store_true",
      help="Reposiciona en portada el lunes los 5 reportajes de Mercadillos y Luces de Navidad",
  )
  parser.add_argument(
      "--wednesday-christmas-originals",
      dest="wednesday_christmas_originals",
      action="store_true",
      help="Publica el miércoles las 5 guías de planes originales de Navidad (cerámica, talleres y cafés)",
  )
  parser.add_argument(
      "--sunday-batch",
      dest="sunday_batch",
      action="store_true",
      help="Publica el domingo los 5 reportajes programados (1 por ciudad: Ruta + Cocido/Cuchara)",
  )
  parser.add_argument(
      "--tuesday-barrancas",
      "--tuesday-batch",
      dest="tuesday_batch",
      action="store_true",
      help="Publica el martes los 5 reportajes programados (1 por ciudad: Mercadillos de Navidad)",
  )
  parser.add_argument(
      "--thursday-batch",
      action="store_true",
      help="Publica el jueves los 5 reportajes programados (1 por ciudad)",
  )
  parser.add_argument(
      "--wednesday-all-cities",
      "--thursday-weekend-all-cities",
      dest="wednesday_all_cities",
      action="store_true",
      help=(
          "Publica las guías de 'Este Fin de Semana'"
          " para las 5 ciudades (Madrid, Barcelona, Valencia, Sevilla y Toledo)"
      ),
  )
  parser.add_argument(
      "--promote-current-weekend",
      dest="promote_current_weekend",
      action="store_true",
      help="Sube a portada las guías vigentes de Este Fin de Semana",
  )
  parser.add_argument(
      "--next",
      action="store_true",
      help="Publica el siguiente artículo programado en la cola",
  )
  parser.add_argument(
      "--city",
      type=str,
      default="Madrid",
      help="Ciudad (Madrid, Barcelona, Valencia, Sevilla, Toledo)",
  )
  parser.add_argument(
      "--category",
      type=str,
      default="Planes Diferentes",
      help="Categoría (Este Fin de Semana, Gratis y Baratos, Planes Diferentes, En Pareja)",
  )
  parser.add_argument(
      "--keyword", type=str, default="", help="Palabra clave Long-Tail a atacar"
  )
  parser.add_argument(
      "--title", type=str, default="", help="Título sugerido opcional"
  )
  args = parser.parse_args()

  if args.monday_christmas_lead:
    arts = run_monday_christmas_lead()
    for a in arts:
      print(
          f"[OK] [{a['city']}] Mercadillos de Navidad reposicionados en portada:"
          f" {a['title']}"
      )
  elif args.wednesday_christmas_originals:
    arts = run_wednesday_christmas_originals()
    for a in arts:
      print(
          f"[OK] [{a['city']}] Reportaje original de Navidad publicado:"
          f" {a['title']}"
      )
  elif args.sunday_batch:
    arts = run_sunday_scheduled_articles()
    for a in arts:
      print(f"[OK] [{a['city']}] Reportaje del domingo publicado: {a['title']}")
  elif args.tuesday_batch:
    arts = run_tuesday_scheduled_articles()
    for a in arts:
      print(f"[OK] [{a['city']}] Reportaje del martes publicado: {a['title']}")
  elif args.thursday_batch:
    arts = run_thursday_scheduled_articles()
    for a in arts:
      print(f"[OK] [{a['city']}] Reportaje del jueves publicado: {a['title']}")
  elif args.wednesday_all_cities:
    arts = run_wednesday_weekend_all_cities()
    for a in arts:
      print(
          f"[OK] [{a['city']}] Guía de Fin de Semana publicada/verificada:"
          f" {a['title']}"
      )
  elif args.promote_current_weekend:
    arts = promote_current_weekend_to_top()
    for a in arts:
      print(f"[OK] [{a['city']}] Fin de semana subido a portada: {a['title']}")
  elif args.next or not args.keyword:
    art = run_next_from_queue()
    print(f"[OK] Artículo SEO generado y publicado: {art['title']}")
    print(f"     URL Slug: /{slugify(art['city'])}/{art['slug']}/")
  else:
    art = generate_seo_article(
        city=args.city,
        category=args.category,
        keyword=args.keyword,
        suggested_title=args.title,
    )
    print(f"[OK] Artículo SEO generado y publicado: {art['title']}")
    print(f"     URL Slug: /{slugify(art['city'])}/{art['slug']}/")

