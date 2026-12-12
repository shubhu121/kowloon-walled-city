from pathlib import Path
from PIL import Image
from io import BytesIO
import base64, os, json, html
os.chdir(Path(__file__).parent)
links=json.loads(Path('links.json').read_text())
refs=links['refs']
p=links['photographs']
c=links['sources']
def link(href,title):
    return '<a target="_blank" rel="noopener" href="'+html.escape(href)+'">'+html.escape(title)+'</a>'
def group(items):
    return ', '.join(link(url,name) for url,name in items)
def image(path,caption,alt,width):
    buf=BytesIO()
    pic=Image.open(path)
    pic.thumbnail((width,1100))
    pic.save(buf,'WEBP',quality=88,method=5)
    src=base64.b64encode(buf.getvalue()).decode()
    return f'<figure class="shot block"><img style="width:100%;height:auto" alt="{alt}" src="data:image/webp;base64,{src}"><figcaption>{caption}</figcaption></figure>'
def frame(index,caption,width=950):
    return image(sorted(Path('frames').glob(f'{index:02d}-*.jpg'))[1],caption,caption,width)
def prints(a,b):
    titles=['South elevation','West elevation','East elevation','West facade','Caged balcony 1','Caged balcony 2','Hardware store','Pharmacy','Dentist','Postboxes','Staircase','Rooftop view','Rooftop buildings','Alley 1','Alley 2','Evening view','South facade']
    return group([(f'https://cityofdarkness.co.uk/wp-content/uploads/Print-{j:02d}.jpg',titles[j-1]) for j in range(a,b+1)])
def album(*items):
    return group([(f'https://rarehistoricalphotos.com/wp-content/uploads/2024/01/kowloon-city-photos-{j:02d}.webp',name) for j,name in items])
def sound(id,name):
    url=next(x for x in links['audio'] if x.endswith(f'/{id}/'))
    return link(url,name)
def row(label,value):
    return f'<tr><th scope="row">{label}</th><td>{value}</td></tr>'
page=f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>One morning in Kowloon Walled City</title>
<style>/* capy:page */</style></head>
<body><main class="page">
<header class="doc-head">
<p class="kicker">Film notes and archive guide</p>
<h1 class="title">One morning in Kowloon Walled City</h1>
<p class="lede">A minute in Hong Kong’s <strong>九龍城寨</strong>, imagined around 1989. The camera follows the change in light from the roofs to the covered streets and back into a courtyard.</p>
</header>
{frame(1,'The opening descent. All film frames on this page come from the reconstruction, not the historical record.',1400)}
<section id="reading">
<h2>Two ways to explore the city</h2>
<div class="cols two block">
<div class="col"><h3>The site model</h3><p>Open <strong>kowloon-site.blend</strong> to orbit the whole district. North is +Y. One Blender unit is one metre. Select an individual building to inspect its properties. The exterior model represents building volumes, lanes, bridges and roof structures, not every room inside them.</p></div>
<div class="col"><h3>The film sets</h3><p>Open <strong>kowloon-film.blend</strong> and scrub frames 1–1440 in camera view. The markers switch between 13 separate sets. Use Rendered view for transparent edges. F12 renders the clean scene in Cycles, before the film’s custom finishing pass.</p></div>
</div>
{image('plan.png','Working plan for the site model, north up. The ochre area marks the low central precinct. Numbers identify modeled parcels, not historic street addresses.','An irregular plan of building clusters and footpaths around a central courtyard.',1250)}
<p>The northern arc of Tung Tau Tsuen Road, the offset lanes and the central opening follow a reading of {link(refs[1],'Suenn Ho’s annotated route map')}. The site spans roughly 204 by 136 metres at its widest points. The smaller property divisions, heights, bridge positions and household fittings are inferred. Compare the model with {link(refs[5],'Ian Lambot’s 1989 aerial photograph')} for the difference between the crowded block and its surroundings.</p>
</section>
<section id="route">
<h2>Following the light</h2>
<p class="intro">The shot boundaries below are exact. The geography between them is an editorial reconstruction. The camera does not retrace a single recorded walk.</p>
<div class="table block"><table><thead><tr><th>Seconds</th><th>What to look for</th></tr></thead><tbody>
{row('0–10','Aerials and washing. Corrugated shelters interrupt a nearly continuous working surface. A low aircraft pass recalls nearby Kai Tak.')}
{row('10–17.75','The light well and balcony cages. Look past the wires for the small family meal visible through an open window.')}
{row('17.75–26.25','A stair landing and a covered lane. Water on the paving picks up the fluorescent tubes and the low red glow of a shrine.')}
{row('26.25–35.75','A repair bench and a noodle workshop. Static on a television, the hot tip of an iron and a hand-fed roller show two different scales of work.')}
{row('35.75–45.25','The wet market and the noodle cook. Red lamp shades warm the produce stalls; steam partly obscures the diners.')}
{row('45.25–54.25','A grocery, a sign for congee and noodles (粥麵) and one for a dentist (牙醫). The tunnel walls fall away and daylight returns.')}
{row('54.25–60','A court inspired by the old yamen precinct. The lens tilts from a low tiled roof toward tiers of residential windows.')}
</tbody></table></div>
<div class="shot-pair block">{frame(7,'The workshop, shot 7. A lamp separates the repairman from the shelves.')}{frame(10,'The cook, shot 10. The lifting gesture and steam use separate layers.')}</div>
<h3>What is documented, and what is imagined?</h3>
<p>The {link(c[1],'M+ photographic essay')} describes connected roofs, densely packed aerials and drying clothes. Lambot documented {link(p[2],'a stair serving three different buildings')}. These details guided the section of the journey from the roof to the shopfronts. The workshops here sit along enclosed lower passages. They feel underground because construction blocked out the sky; the film does not assert that these businesses occupied excavated basements.</p>
<p>The repairman, the cook, the market and the two views of the court are composites. Their addresses, faces and gestures are fictional. The market aisle is wider than the service passage to make the stalls and the crowd legible. The last court evokes the contrast between low historic halls and later tenements, not an exact elevation of the yamen.</p>
</section>
<section id="sources">
<h2>Photographs and interior references</h2>
<p>Start with Greg Girard and Ian Lambot’s {link(refs[4],'City of Darkness Revisited')}. Their {link(refs[11],'print catalogue')} is indexed below by subject. The links open the photographers’ published reference images, not textures from the film.</p>
<div class="table block"><table><thead><tr><th>Study</th><th>Photographs</th></tr></thead><tbody>
{row('Outer faces',prints(1,4))}{row('Balconies',prints(5,6))}{row('Businesses',prints(7,9))}{row('Circulation',prints(10,11))}{row('Roof level',prints(12,13))}{row('Lanes and edges',prints(14,17))}
</tbody></table></div>
<h3>Museum records</h3>
<p>{group([(p[1],'Tung Tau Tsuen Road, 1987'),(p[0],'Children on Rooftop, 1989'),(refs[6],'Caged Balconies, 1990'),(p[3],'Alley View #2, 1990'),(refs[7],'South Elevation, 1990')])}. For other workshops see the rubber and roast-meat factory photographs reproduced in {link(c[2],'Kowloon Walled City Revisited: Photography and Postcoloniality')}.</p>
<h3>Other angles and daily work</h3>
<p>The {link(c[8],'Rare Historical Photos compilation')} mixes historic pictures with later representations. These are useful comparisons; the Japanese recreation and the park model are not period photographs.</p>
<ul>
<li>Roof mass and form: {album((3,'1989 oblique'),(11,'the wider neighbourhood'),(28,'central opening'),(17,'low halls'),(20,'facade detail'))}.</li>
<li>Street level: {album((4,'enclosed lane'),(22,'dental signs'),(19,'balconies'),(10,'playground edge'),(21,'pedestrians'))}.</li>
<li>Domestic labour: {album((13,'drawing water'),(14,'the tap at the clinic'),(15,'food preparation'),(18,'restaurant tables'))}.</li>
</ul>
<p>Further reading: {link(c[7],'South China Morning Post gallery')} and {link(links['interview'],'Girard on photographing the city')}.</p>
</section>
<section id="surveys"><h2>Drawings and moving images</h2>
<p><strong>Routes.</strong> Ho’s M+ research archive includes the {link(refs[1],'annotated sequence of six routes')}, the {link(refs[0],'20 November 1991 route sheet')} and the {link(refs[2],'five-route drawing of 21 November')}. Follow the parallel north–south lanes before tracing the short turns on the west side.</p>
<p><strong>Section.</strong> The {link(c[3],'Japanese survey cross-section')} illustrates occupied strata, interruptions in the roofline and lower workshops. Read it alongside {link(refs[8],'Spatial Structure of the Kowloon Walled City Slum, Hong Kong')} and {link(refs[9],'Sofía Quiroga’s analysis through pictures and drawings')}.</p>
<p><strong>Documentary material.</strong> The {link(c[6],'1989 ORF documentary')} describes rainwater and businesses in lanes that once saw daylight. Its transcript informed the treatment of covered streets. The following M+ links are archive records, not a claim to have viewed restricted tapes: {link(c[5],'Suenn Ho’s research archive')}, {link(p[6],'cassette 1, routes and roof garden')}, {link(p[7],'cassette 2')}, {link(links['tapes'][0],'RTHK material on cassette 3')}, {link(links['tapes'][1],'Po-Chih Leong and Ho, cassette 6')} and {link(p[5],'phase one clearance')}.</p>
{frame(13,'Courtyard, shot 13. The contrast between the tiled roof and apartment walls is the visual link to the model’s central precinct.',1280)}
</section>
<section id="production"><h2>How the film was made</h2>
<p>Original AI-generated photographic plates provide weathering, faces and much of the lighting. Depth Anything V2 estimates were combined with constructed perspective surfaces and hand-set distances in Blender 4.3. The signs and doorway sit in front of reconstructed backgrounds. Cables and aerials are modeled, and moving figures use layered cutouts and shape keys rather than fully rigged bodies. The illusion is strongest from the intended cameras; small distortions and limited crowd motion remain.</p>
<p>A custom CPU renderer evaluated the Blender meshes and camera animation at 3840 × 2160. Motion filtering, light bloom, steam, water movement, grain and colour balance are part of the master pass. These are not archival frames.</p>
<h3>Sound sources</h3>
<p>The stereo mix combines newly designed effects with later field recordings. None is presented as sound recorded in the Walled City. The following Freesound recordings were released under {link('https://creativecommons.org/publicdomain/zero/1.0/','CC0')}:</p>
<ul>
<li>Hong Kong: {sound(620682,'suihk, Wetmarket')}; {sound(563718,'martian, general market')} and {sound(19316,'butchers at work')}; {sound(91392,'polymorpheva, Wan Chai food market')}.</li>
<li>Open air: {sound(648468,'tbaucom, landing overflight')}; {sound(360778,'dnlburnett, morning street')}; {sound(501179,'shelbyshark, neighbourhood birds')}.</li>
<li>Close detail: {sound(334457,'evsecrets, wet footsteps')}; {sound(135150,'mlsprovideos, dripping water')}; {sound(585516,'ahriik, water in a metal pot')}.</li>
</ul></section>
<footer>One morning in Kowloon Walled City, 60 seconds at 24 frames per second. Historical photographs remain with their respective rights holders. Download this guide to open the external archive links in a browser.</footer></main></body></html>'''
Path('output/kowloon-field-guide.html').write_text(page)
