# Third-party track geometry notice

The centreline and track-width data in `tumftm_centerlines_v393.json` are sourced from TUMFTM/racetrack-database at commit `e59595d1f3573b30d1ded6a08984935b957688e0`, under the upstream repository's LGPL-3.0 licence.

Upstream repository: https://github.com/TUMFTM/racetrack-database
Upstream README: https://github.com/TUMFTM/racetrack-database/blob/e59595d1f3573b30d1ded6a08984935b957688e0/README.md
Upstream licence: https://github.com/TUMFTM/racetrack-database/blob/e59595d1f3573b30d1ded6a08984935b957688e0/LICENSE

The upstream README states that centreline points originate from OpenStreetMap and are smoothed, while track widths are extracted from satellite imagery. Upstream explicitly warns that source quality varies by location. Accordingly, the data pack records a separate quality status per circuit. Only Austin and Monza are marked accepted for pilot based on the V136 alignment audit. Abu Dhabi is explicitly rejected by V136. The remaining circuits are present but unaudited; they are not production-approved. Imola is missing from this pinned source snapshot.

No source geometry is silently treated as validated, and no track width or coordinate is fabricated.
