"""Render a thematic atlas from the same geographic records as the illustrated map."""
import json
from html import escape

from atlas_projection import WIDTH, HEIGHT, project, projection

ATLAS_HEAD = ('<link rel="stylesheet" href="/assets/atlas.css?v=20261206d">'
              '<script src="/js/atlas.js?v=20261203" defer></script>')
# These offsets position type only. Points always use the source coordinates.
CITY_LABELS = {
    'Szczecin': (7, -7, 'start'), 'Gdańsk': (-7, -7, 'end'),
    'Kraków': (6, 18, 'start'), 'Katowice': (-8, 8, 'end'),
    'Kielce': (9, -1, 'start'), 'Łódź': (7, 3, 'start'),
    'Wrocław': (7, -6, 'start'), 'Rzeszów': (7, 0, 'start'),
}
# Drawings stay beside their reference points, leaving the city type unobstructed.
ILLUSTRATIONS = {
    'wiatr-szymankowo': (3, -58, 60), 'slonce-brudzew': (0, -41, 41),
    'elektrownia': (-52, -47, 49), 'Dolny Śląsk': (-56, -52, 50),
    'cementownia': (-19, -49, 45), 'Świętokrzyskie': (39, -32, 38),
    'transport': (-49, -55, 53), 'budynki': (-22, -85, 80),
}
# Where a theme coincides with a city, the existing city label names the point.
THEMES = (
    ('energia', 'Energia', 'wiatr',
     [('wiatr-szymankowo', 'Szymankowo', 9, 6), ('slonce-brudzew', 'Brudzew', -9, 1),
      ('elektrownia', 'Bełchatów', 9, -6)],
     'Wiatr w Szymankowie, słońce w Brudzewie, węgiel brunatny w Bełchatowie. W kalkulatorze stosujemy średnią dla Polski.',
     '/oblicz-energie-2025.html', 'Wskaźniki energii elektrycznej'),
    ('materialy', 'Materiały', 'kruszywa',
     [('Dolny Śląsk', 'Dolny Śląsk', -8, -4), ('Świętokrzyskie', 'Świętokrzyskie', 9, 22),
      ('cementownia', 'Górażdże', -9, -6)],
     'Na Dolnym Śląsku i w Świętokrzyskiem zaznaczyliśmy miejsca wydobycia kruszyw. Produkcję cementu pokazujemy na przykładzie cementowni Górażdże.',
     '/wyroby.html', 'Dane dla wyrobów budowlanych'),
    ('transport', 'Transport', 'transport', [('transport', '', 0, 0)],
     'Wskaźnik dotyczy przewozu 1 t ładunku na odległość 1 km. Pochodzi z niemieckiego zbioru danych.',
     '/dane/polca-truck-40t-default-2026.html', 'Wskaźnik transportu drogowego'),
    ('budynki', 'Budynki', 'budynki', [('budynki', '', 0, 0)],
     'Do oceny budynku potrzebne są dane o materiałach i zużyciu energii. Przewodnik wyjaśnia, jak je dobrać.',
     '/zastosowanie-danych.html#budynek', 'Dobór danych dla budynku'),
)


def draw_map(geography, topics):
    params = projection(geography['country']['coordinates'][0])
    items = {item['id']: item for item in topics['items']}
    drawing = [f'<image href="/images/polca-atlas-fizyczny.webp?v=20261206d" width="{WIDTH}" height="{HEIGHT}"/>']
    grid = []
    for lon in (16, 20, 24):
        x, _ = project(lon, 52, params)
        grid.append(f'<path d="M{x:.1f} 0v496"/><text x="{x+4:.1f}" y="485">{lon}°E</text>')
    for lat in (50, 52, 54):
        _, y = project(20, lat, params)
        grid.append(f'<path d="M35 {y:.1f}h655"/><text x="44" y="{y-4:.1f}">{lat}°N</text>')
    drawing += ['<g class="ea-grid">', *grid, '</g>',
                '<text x="141" y="28" class="ea-sea">Bałtyk</text>',
                '<g class="ea-north" transform="translate(658 26)"><text text-anchor="middle" y="0">N</text>'
                '<path d="m0 7 6 22-6-4-6 4z"/></g>']
    shared_cities = {(item['lon'], item['lat']): item['id']
                     for item in topics['items'] if item['kind'] == 'topic'}
    for theme, _, _, places, *_ in THEMES:
        drawing.append(f'<g class="ea-choice ea-{theme}">')
        for key, name, dx, dy in places:
            item = items[key]
            x, y = project(item['lon'], item['lat'], params)
            ix, iy, size = ILLUSTRATIONS[key]
            drawing.append(f'<path class="ea-leader" d="M{x:.1f} {y:.1f}l{ix+size*.5:.1f} {iy+size*.68:.1f}"/>')
            drawing.append(f'<image class="ea-sketch" x="{x+ix:.1f}" y="{y+iy:.1f}" width="{size}" height="{size}" '
                           f'href="/images/mapa-symbol-{escape(item["icon"])}.webp"/>')
            drawing.append(f'<g class="ea-place" transform="translate({x:.1f} {y:.1f})"><circle r="10"/>'
                           '<path d="m0 -5 5 5-5 5-5-5z"/>')
            if name:
                anchor = 'start' if dx > 0 else 'end'
                drawing.append(f'<text x="{dx}" y="{dy}" text-anchor="{anchor}">{escape(name)}</text>')
            drawing.append('</g>')
        drawing.append('</g>')
    for city in geography['cities']:
        x, y = project(city['lon'], city['lat'], params)
        dx, dy, anchor = CITY_LABELS.get(city['name'], (7, -7, 'start'))
        shared = shared_cities.get((city['lon'], city['lat']), '')
        drawing.append(f'<g class="ea-city" transform="translate({x:.1f} {y:.1f})"><circle r="2.9" data-shared="{shared}"/>'
                       f'<text x="{dx}" y="{dy}" text-anchor="{anchor}">{escape(city["name"])}</text></g>')
    names = ', '.join(sorted(city['name'] for city in geography['cities']))
    return (f'<svg class="ea-map" viewBox="35 0 655 496" role="img" aria-labelledby="ea-title ea-desc">'
            f'<title id="ea-title">Rzeźba terenu Polski i miasta</title><desc id="ea-desc">{escape(names)}. '
            'Kolory tła przedstawiają ukształtowanie terenu.</desc>' + ''.join(drawing) + '</svg>')


def atlas(root, *, full=False):
    geography = json.loads((root / 'content/home-map.json').read_text())
    topics = json.loads((root / 'content/topic-map.json').read_text())
    filters = ['<label><input type="radio" name="atlas-temat" value="wszystkie" checked><span>Wszystkie</span></label>']
    count = sum(len(theme[3]) for theme in THEMES)
    notes = [f'<div class="ea-note ea-choice ea-wszystkie"><div><p>Na mapie przedstawiamy {count} przykładów. '
             'Szkice oznaczają miejsca wytwarzania energii, wydobycia kruszyw i produkcji cementu. Przy Poznaniu pokazujemy transport, a przy Warszawie budynki.</p>'
             '<a href="/datasety.html">Katalog danych poLCA&nbsp;<span aria-hidden="true">→</span></a></div></div>']
    for key, label, icon, _, note, href, link in THEMES:
        filters.append(f'<label><input type="radio" name="atlas-temat" value="{key}">'
                       f'<span>{label}</span></label>')
        notes.append(f'<div class="ea-note ea-choice ea-{key}">'
                     f'<img src="/images/mapa-symbol-{icon}.webp" width="72" height="72" alt="">'
                     f'<div><p>{escape(note)}</p><a href="{escape(href)}">{escape(link)}&nbsp;'
                     '<span aria-hidden="true">→</span></a></div></div>')
    full_link = ('<a href="#ilustracja">Mapa ilustrowana <span aria-hidden="true">↓</span></a>' if full
                 else '<a data-atlas-full href="/mapa-danych.html">Pełna mapa <span aria-hidden="true">↗</span></a>')
    heading = 'Tematy mapy' if full else 'Mapa danych środowiskowych'
    return f'''<section class="environment-atlas" aria-labelledby="atlas-heading">
<header class="ea-heading"><h2 id="atlas-heading">{heading}</h2>{full_link}</header>
<fieldset class="ea-filters"><legend class="ea-sr">Temat mapy</legend>{''.join(filters)}</fieldset>
<div class="ea-canvas"><div class="ea-scroll" tabindex="0" role="region" aria-label="Mapa Polski, po powiększeniu można ją przesuwać">{draw_map(geography, topics)}</div></div>
<div class="ea-legend"><span>Miasto</span><span>Przykład tematu</span><span class="ea-relief-key" aria-label="Skala wysokości terenu od 0 do 2600 metrów nad poziomem morza">0 <i></i> 2600 m n.p.m.</span><label class="ea-zoom"><input type="checkbox" aria-label="Powiększenie mapy"><span class="ea-enlarge">Powiększ +</span><span class="ea-reduce">Pomniejsz −</span></label></div>
{''.join(notes)}</section>'''
