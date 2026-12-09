# FREQ 005 to 009: reference board (CIRCUIT_QUALITY P1)

References gathered Dec 9, 2026, before any code, one section per episode plus the shared technique sources. Image
hosts (Wikimedia) are closed to the build computer, so the board is links to open, each with what to take from it.
The visual check is the look-test stills in both shapes, rendered from the world pages before any full render (L3).

## Shared technique: how top anime-style 3D reads as hand-drawn

| Source | What we take |
| --- | --- |
| [Guilty Gear Xrd art style, GDC 2015 talk (Junya C. Motomura)](https://gdcvault.com/play/1022031/GuiltyGearXrd-s-Art-Style-The), [slides](https://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf) | Inverted-hull outlines with per-vertex width; hand-edited normals so shading falls in clean shapes; a step (two-tone) cel shader with a per-object light vector animated per shot; stepped keys, no in-betweening, poses pushed per frame; limb scale exaggeration toward camera. For us: the ink figure keeps its hull outline and gold rim on the key side only, and hero beats (the top of a climb, a finish line, a ring launch) get 2 to 3 held impact frames. |
| [Moebius-style post-processing (Maxime Heckel)](https://blog.maximeheckel.com/posts/moebius-style-post-processing), [three.js forum: outlines as a post process](https://discourse.threejs.org/t/how-to-render-full-outlines-as-a-post-process-tutorial/22674), [normal + depth edges](https://discourse.threejs.org/t/edge-detection-with-normal-and-depth/7929) | The L1 ink pass: depth and view-normal prepass, Sobel lines on creases and ridgelines, weight scaled to frame height, faded with distance, sky, water, cloud, fog and particles unlined. |
| [Weathering With You worldbuilding (AWN, Hiroshi Takiguchi)](https://awn.com/news/exclusive-weathering-you-worldbuilding-hiroshi-takiguchi), [Anime-style clouds in Blender (80.lv)](https://80.lv/articles/anime-style-clouds-in-blender-step-by-step-tutorial), [The art of clouds, Yoichi Nishikawa (ANN)](https://www.animenewsnetwork.com/convention/2024/all-the-news-from-anime-expo/the-art-of-clouds-yoichi-nishikawa-journey-goh-q-a/.212591) | Skies carry the emotion: cloud masses as flat colour blocks lit hard from the sun side, a bright rim on the lit edge, long gradients, light as the subject. Cloud seas (005), fog banks (007, 009) and sunrise skies (006, 008) are built this way. |
| [Islamic star patterns (Craig Kaplan)](https://cs.uwaterloo.ca/~csk/other/starpatterns/), [Girih](https://en.wikipedia.org/wiki/Girih), [Kaplan and Salesin 2004](https://cs.uwaterloo.ca/~csk/publications/Papers/kaplan_salesin_2004_b.pdf) | 007's drop: the cable web folds into a rotating ten-fold girih lattice (the song is Arabesque electronic). Built from the polygons-in-contact method in a fragment shader. |
| Hub: `CAMERA.md`, `DIRECTION.md` (rules 4 and 5), `TRANSITIONS.md`, `LOOPING.md`, `CIRCUIT_QUALITY.md` | Every shot names its light, eases its motion, picks its transition for a reason, and the last frame is the first. |

## 005 · I PRIORITIZE MYSELF · Machu Picchu

| Source | What we take |
| --- | --- |
| [Inti Punku, the Sun Gate](https://en.wikipedia.org/wiki/Sun_Gate) | Ridge SE of the citadel, about 2,745 m, 290 m above it; first view of the whole sanctuary, Huayna Picchu and the Urubamba; the solstice sun rises through it. Shot 4 and 5. |
| [Machu Picchu (National Geographic)](https://www.nationalgeographic.com/travel/world-heritage/article/machu-picchu), [Smarthistory](https://smarthistory.org/?p=1631), [Key structures (machupicchu.org)](https://www.machupicchu.org/how-to-identify-key-structures-in-machu-picchu-expert-insights.htm) | Layout: agricultural terraces, the Intihuatana stone, the Temple of the Sun, trapezoid doorways and niches, mortarless ashlar walls. |
| [Intihuatana stone (World History Encyclopedia)](https://www.worldhistory.org/image/2340/intihuatana-stone-machu-picchu/) | The carved stone's shape for shot 8. |
| [Sunrise photo, Commons](https://www.Wikipedia.org/wiki/File:Peru_Machu_Picchu_Sunrise_2.jpg), [Smithsonian gallery](https://www.smithsonianmag.com/travel/to-see-the-magnificence-and-majesty-of-machu-picchu-without-the-hike-check-out-these-amazing-images-180988959/) | Cloud in the gorge at dawn, the sun line on the terraces, Huayna Picchu standing out of the cloud. |

## 006 · I WAKE UP WITH PURPOSE AND FINISH WITH PRIDE · Panathenaic Stadium

| Source | What we take |
| --- | --- |
| [National Geographic](https://www.nationalgeographic.com/travel/article/things-to-do-olympic-panathenaic-stadium), [Discover Greece](https://www.discovergreece.com/experiences/panathenaic-stadium-athens-kallimarmaro), [Protothema: the 2,353-year-old route](https://en.protothema.gr/2024/10/12/kallimarmaro-panathinaiko-stadium-the-secrets-of-a-2353-year-old-route/) | The all-marble horseshoe, the hairpin track and herms at the turn, the tunnel at the curved end, Ardettos Hill behind; the marathon finish. |
| [Davide Apicella photographs (Divisare)](https://divisare.com/projects/380488-davide-apicella-panathenaic-stadium-athens), [360 view](https://www.360cities.net/en/image/panathinaiko_stadium) | How the white marble takes low sun, tier shadows, and the view of Lycabettus and the Acropolis from the top rows. |
| [Athens Marathon on the ancient route (Greek Reporter)](https://greekreporter.com/2025/11/08/athens-greece-host-authentic-marathon/) | The finish line set-up for shot 12. |

## 007 · I FOLLOW THROUGH ON WHAT I COMMIT TO · Brooklyn Bridge

| Source | What we take |
| --- | --- |
| [Brooklyn Bridge (HISTORY)](https://www.history.com/articles/brooklyn-bridge), [NYC Tourism guide](https://www.nyctourism.com/articles/guide-to-the-brooklyn-bridge/), [Time Out walk](https://www.timeout.com/newyork/attractions/brooklyn-bridge-history-walk-plazas-squares) | The raised wooden promenade over the traffic, the granite towers with pointed Gothic arches, the stays and suspenders crossing into a web, the Manhattan approach. |
| [Emily Warren Roebling (National Trust)](https://savingplaces.org/stories/emily-warren-roebling-cornerstone-construction-brooklyn-bridge), [The Great Bridge (The Marginalian)](https://www.themarginalian.org/index.php/2012/07/02/the-great-bridge-david-mccullough/) | The story behind the location line; the Roebling plaque on the tower, shown as a gleam. |
| [James Maher Photography](https://jamesmaherphotography.com/?p=4721) | Weather and light on the promenade at night and dawn. |

## 008 · MY VOICE MATTERS · Lincoln Memorial

| Source | What we take |
| --- | --- |
| [NPS: exterior features](https://www.nps.gov/linc/learn/historyculture/exterior-features.htm) | 36 fluted Doric columns, 44 ft, 12 drums each, plus two at the entrance; columns and walls lean slightly inward; steps rise from the Reflecting Pool to the plaza; buttresses with 11 ft carved tripods; the state-name friezes. |
| [NPS: the steps](https://www.nps.gov/places/lincolnsteps.htm), [NPS: Reflecting Pool](https://www.nps.gov/places/000/lincoln-memorial-reflecting-pool.htm), [NPS: views and vistas](https://www.nps.gov/articles/000/lincoln-memorial-cultural-landscape-views-and-vistas.htm) | The axis down the pool to the Washington Monument; the steps' history, handled with care (treatment, "Care with the location"). |
| [100 years in photos (National Geographic)](https://www.nationalgeographic.com/travel/article/see-hundred-years-lincoln-memorial-in-stunning-photos), [Travel photo guide](https://ihitthebutton.com/lincoln-memorial/) | Floodlit night look, dawn reflections, the colonnade from outside. |

## 009 · CONNECT WITH EASE · Golden Gate Bridge

| Source | What we take |
| --- | --- |
| [Photo spots and viewpoints](https://wherearethosemorgans.com/best-view-of-golden-gate-bridge-photography/), [Genkin photo guide](https://genkin.org/guides/golden-gate-bridge) | Battery Spencer's view down onto the north tower; Fort Point under the south arch; the Crissy Field shore. |
| [Fog shroud (Unsplash)](https://unsplash.com/photos/golden-gate-bridge-shrouded-in-fog-over-water-CYnJtMzafYw), [QT Luong fog photographs](https://terragalleria.com/pictures-subjects/fog/picture.fog.usca20486.html) | Fog pouring over the headlands and through the towers; the towers above a fog sea. |
| [Fort Point at twilight](https://flic.kr/photos/dalecruse/54984903250), [Upright at Fort Point](https://flic.kr/photos/dalecruse/52373103757) | The arch and the tower legs from below, for shot 10. |
