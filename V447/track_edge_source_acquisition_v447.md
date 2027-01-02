# V447 — acquisition plan for definitive track corridors

Date: 2027-01-01
Scope: Abu Dhabi / Yas Marina, Imola, Zandvoort
Purpose: obtain defensible station-local left/right track-edge geometry for V393 duels.
Status: source research complete; authoritative edge-coordinate files not yet obtained.

## Executive decision

Do not promote the current uniform corridors to definitive:
- Abu Dhabi: V442's 12 m total corridor is a provisional gameplay assumption.
- Imola: V440/V394's 9 m total corridor is a provisional gameplay assumption.
- Zandvoort: V444's 10 m total corridor is based on a 2015 historical nominal width, predating the 2020/21 rebuild; QA only.

The required source is not a centreline, a track map image, a nominal width, marshal-post labels, or a single width value. It is a current, layout-matched, metric vector survey of the actual left and right track edges, with a known direction, coordinate reference system, and version/date.

## FIA format requirement

The FIA 2024 Circuit Drawing Format, Release 5, specifies:
- AutoCAD DWG, units in metres, scale 1, direct orthonormal reference, consistent coordinate system.
- Track edges are separate polylines: F1_TRACK_LEFT and F1_TRACK_RIGHT.
- Corresponding 3D edge layers F1_TRACK_LEFT_3D and F1_TRACK_RIGHT_3D are also specified.
- Exactly one polyline per edge layer.
- Track centreline is a separate 3D polyline when edge geometry is not supplied in 3D.

Primary reference:
https://www.fia.com/sites/default/files/list_of_requirements_for_the_circuit_drawing_2024.pdf

Relevant sections: pages 2-3, especially lines describing metres/scale/coordinate reference and the two edge layers. This is the best acquisition specification for our use.

## Circuit-by-circuit evidence found

### Abu Dhabi — Yas Marina
- FIA 2026 event circuit map exists and identifies the current 5.281 km centreline, 16 turns, marshal posts, sectors and a track-limit marker.
- Yas Marina Circuit's own venue overview identifies the venue as FIA Grade 1 and publishes a circuit diagram. Its older overview contains a nominal 11 m circuit statement; a separate brochure describes the Grand Prix layout as minimum 12 m. These are not station-local edge coordinates and are inconsistent as general nominal figures. Neither justifies a uniform 12 m edge profile.
- Existing V432 OSM centreline and V442 profile remain useful for stationing but cannot certify local left/right edges.

Sources:
- FIA 2026 circuit map: https://www.fia.com/system/files/decision-document/2026_yas_marina_event_-_circuit_map_-_f2_-_yas_marina_2026.pdf
- Yas Marina venue overview: https://author.myconnect.ae/-/media/yasconnect/project/ymc/venuehire/yas-marina-circuit-overview.pdf
- Yas Marina brochure: https://static.myconnect.ae/-/media/yasconnect/project/ymc/track-hire-detail-page/brochure/yas-marina-circuit-overview.pdf

Required acquisition: current Yas Marina CAD/DWG survey with F1_TRACK_LEFT and F1_TRACK_RIGHT for the 2021+ Grand Prix layout, plus its coordinate system and revision date. If unavailable, acquire a georeferenced orthophoto / survey-grade aerial and digitize the white-line edges, then validate against official length and FIA event map. Do not infer the edge from the centreline plus nominal 12 m.

### Imola
- FIA 2025 F1 media kit publishes a circuit map, but it is an event/site map rather than a metric left/right edge survey.
- A 2024 WEC Imola map identifies the layout and sector landmarks; it is not an edge-coordinate dataset.
- Existing V361 centreline and V394 9 m uniform corridor are provisional; V396 telemetry alignment remains rejected. The 14.29 m difference between the V440 motion profile and geometry is within the existing 25 m loader contract, but does not prove boundary accuracy.

Sources:
- FIA 2025 Imola media kit: https://www.fia.com/sites/default/files/imola_-_media_kit_-_2025.pdf
- 2024 WEC Imola circuit map: https://www.endurance-info.com/sites/default/files/2024-04/Trac%C3%A9%20circuit%20Imola.pdf

Required acquisition: current Autodromo Enzo e Dino Ferrari / FIA CAD-DWG edge survey for the 2024+ F1 layout, or survey-grade orthophoto with georeferencing. Must include left/right white-line boundaries and coordinate metadata. Use 4.909 km official layout as an identity/length check, not as a substitute for edge geometry.

### Zandvoort
- FIA Race Director circuit map identifies 4,259 m centreline and marshal posts, but explicitly says “Not to scale”; the M labels are marshal-post identifiers, not widths.
- FIA 2025 F1 media kit gives the modern 4.259 km, 14-turn layout. It does not publish track-edge coordinates.
- The V444 10 m value comes from a 2015 historical nominal reference, before the 2020/21 redesign; it must not be used as current measured width.

Sources:
- FIA Race Director circuit map: https://www.fia.com/sites/default/files/round_2_circuit_map.pdf
- FIA 2025 media kit (Zandvoort section): https://api.fia.com/sites/default/files/f1_gulf_air_bahrain_grand_prix_2025_media_kit_09042025_final.pdf

Required acquisition: current Circuit Zandvoort / FIA CAD-DWG edge survey for the post-2020/21 layout. If unavailable, use a current georeferenced orthophoto and digitize the painted white-line edges, taking care around banking, kerbs, pit lane, and track modifications. The 2015 nominal width is rejected as a production input.

## Acceptance contract for V448+ (proposed)

A circuit can be marked DEFINITIVE only when all checks pass:
1. Provenance: identifiable issuing body / circuit operator, file revision/date, layout year, licence/usage terms.
2. Geometry: left and right edge polylines are present, closed/continuous as appropriate, metrically scaled, and in a documented CRS.
3. Direction and stationing: direction of travel confirmed; edge stations projected onto a single centreline without swaps or crossing.
4. Width profile: compute left/right offsets independently at each station; no constant-width extrapolation through corners.
5. Validation: compare centreline length and alignment to the matching official FIA event layout; investigate every material deviation.
6. Sampling: preserve source vertices and resample at a controlled interval (target <= 1 m for duel geometry); retain local curvature and banking metadata where available.
7. Topology: no self-intersections, edge crossing, negative width, abrupt unexplained width jumps, or mismatched start/finish closure.
8. Track definition: separate asphalt/white-line edge from kerbs, painted run-off, asphalt run-off, and pit lane. The game must explicitly choose the legal track boundary; do not silently include run-off.
9. Runtime: generate V393 width_left_m / width_right_m arrays from the edge polylines, with provenance metadata and source checksum.
10. Fail closed: missing or stale edge data means QA/provisional only; no production certification.

## Acquisition order

1. Request the current FIA circuit drawing / CAD extract from each circuit operator (Yas Marina Circuit, Autodromo Internazionale Enzo e Dino Ferrari, Circuit Zandvoort) or their ASN. Ask specifically for the F1-track left/right edge polylines, not a marketing map.
2. Check FIA event decision-document attachments for circuit-map revisions and track-limit changes, but treat them as corroboration, not survey geometry.
3. If CAD is not releasable, use georeferenced orthophoto/survey data under a clear licence and perform a documented digitization/validation process.
4. Only then replace V437/V440/V444 assumptions and remove the V446 production gate for each circuit individually.


## Update 2027-01-01 — verified nominal-width correction and direct operator contacts

A further official Yas Marina source changes the earlier interpretation:
- The Yas Marina Circuit venue overview explicitly states "CIRCUIT 11 Meters" for its then-published circuit configuration.
- The same official overview's configuration panel lists FULL GRAND PRIX CIRCUIT as 5.55 km and WIDTH: 12M. This is a venue-hire overview, not the current 2026 F1 geometry; its 5.55 km length does not match the FIA 2026 5.281 km configuration.
- The FIA 2026 Abu Dhabi media kit confirms the current F1 layout length 5.281 km and 16 turns.
Conclusion: 12 m is an official published nominal width for a Grand Prix configuration, but the brochure is not demonstrably the current 2026 revision and supplies no station-local edge coordinates. Retain provisional classification; do not silently apply the brochure's 5.55 km drawing to the current 5.281 km route.

Additional official source:
https://author.myconnect.ae/-/media/yasconnect/project/ymc/venuehire/yas-marina-circuit-overview.pdf
https://www.fia.com/sites/default/files/document.pdf

## Direct acquisition channels confirmed

These are published operator contacts, not inferred addresses:
- Yas Marina Circuit: business enquiry +971 (0)2 497 9000; official contact form https://www.yasmarinacircuit.com/en/contact-us ; business enquiry page https://www.yasmarinacircuit.com/en/quote
- Formula Imola S.p.A.: info@autodromoimola.it; +39 0542 655111; official general enquiry form https://www.autodromoimola.it/en/general-inquiry/
- MASCOT Circuit Zandvoort: info@circuitzandvoort.nl; +31 (0)23 5 740 740; official contact form https://www.circuitzandvoort.nl/en/contact/

No request has been submitted and no CAD file has been received. The project owner must authorize sending an external request and provide the sender identity if a message is to be sent on their behalf.

## Exact request wording for the technical departments

Subject: Request for current F1 circuit edge geometry (left/right track boundaries) for non-commercial simulation research

Please could you confirm whether you can provide, or direct us to the department responsible for, the latest metric CAD/GIS drawing for the Formula One Grand Prix configuration of your circuit?

The required data is specifically:
- the surveyed left and right track-edge polylines (FIA layers F1_TRACK_LEFT / F1_TRACK_RIGHT, or equivalent);
- the matching circuit centreline and, if available, 3D elevation/banking;
- coordinate reference system, units, scale, revision date and layout validity date;
- a definition of whether the polylines represent the legal track boundary (white line), asphalt edge, kerb edge, or another boundary;
- permitted use / redistribution conditions for a non-commercial motorsport simulation.

A georeferenced orthophoto or survey-grade GIS export is also useful if CAD cannot be shared. A marketing map or nominal track width alone would not meet the geometric requirement.

We only need the current Grand Prix layout and can work with a simplified export if the full engineering drawing is confidential. If the file cannot be shared, a written confirmation of the correct data custodian or a controlled-access procedure would be appreciated.

## Explicit non-findings

No public source located in this research pass provides downloadable, current, station-local left/right edge coordinates for all three circuits. Public FIA maps are useful for layout identity and race-control landmarks, not enough to compute definitive corridor widths. Do not claim definitive status until the actual edge files or a validated equivalent are acquired.


## Décision de jeu — 2027-01-01 (additif, sans effacer l'historique)

Les couloirs uniformes sont désormais **verrouillés comme paramètres définitifs de gameplay** : Abu Dhabi 12 m (6 m par côté), Imola 9 m (4,5 m par côté), Zandvoort 10 m (5 m par côté). Cette décision remplace leur caractère provisoire dans les règles internes de simulation ; elle ne transforme pas ces valeurs en relevés réels FIA. Le contrôle de certification de production V448 reste donc séparé et fermé tant que des polylignes métriques locales gauche/droite ne sont pas obtenues. Le 10 m de Zandvoort est explicitement une hypothèse de gameplay, et non une mesure actuelle du circuit.

Le développement et les tests de duel doivent consommer ces hypothèses verrouillées sans attendre les plans CAD. Toute interface ou garde qui exige encore le mot-clé `provisional` pour autoriser les tests de gameplay doit être alignée sur le statut `gameplay_locked_*`, sans lever le contrôle de certification de production.
