# Changelog

This file records notable user-facing and operational changes to Crestmap.

The project did not previously maintain Git tags or a changelog. Entries through
0.1.192 were reconstructed from commit dates, commit messages, and version values
in the Makefile and deployment manifests. Dates below are supporting commit dates,
not independently recorded production deployment times. Merge-only commits are
omitted in favor of their underlying change commits. Range headings group related
development eras and do not imply that every intermediate version number shipped.

## Unreleased

### 0.1.382 - 2026-12-01

- Move freezing snowflake pins to a nearby clear spot when road-weather badges such as SNOW would overlap them. Recheck placement after weather markers redraw and map zooms. No schema migration or reauthentication is required.

### 0.1.381 - 2026-12-01

- When modeled air is freezing now at a road sample, show only its current contour and popup reading at that location; keep forecast guidance for other road samples. No schema migration or reauthentication is required.

### 0.1.380 - 2026-12-01

- Show one snowflake pin at a location with both current or recent freezing and forecast freezing, with both readings in its popup. Keep light pins for forecast-only locations and remove the cramped hover tooltip. No schema migration or reauthentication is required.

### 0.1.379 - 2026-12-01

- Extend future freezing road guidance from three to six hours to match the hourly temperature popup; modeled temperatures must still be at or below 32°F before a road section is highlighted. No schema migration or reauthentication is required.

### 0.1.378 - 2026-12-01

- Center the dismiss icons in the NWS and freezing warning panels with matching geometric crosses. No schema migration or reauthentication is required.

### 0.1.377 - 2026-12-01

- Show smaller light blue snowflake sample pins for future freezing forecasts, including locations that also have recent freezing guidance. Forecast pin popups show the modeled temperature and forecast time. No schema migration or reauthentication is required.

### 0.1.376 - 2026-12-01

- Narrow the future freezing contour while retaining white outlines on both lines, and place road contours and sample pins below weather labels and incident markers. Describe recent and forecast freezing together when both are shown. No schema migration or reauthentication is required.

### 0.1.375 - 2026-12-01

- Keep the current or recent freezing contour solid where forecast guidance overlaps it; show forecast freezing as a light blue underlay or a separate solid line. No schema migration or reauthentication is required.

### 0.1.374 - 2026-12-01

- Center road-weather labels and show the next six hourly air-temperature forecasts in rain, wet, snow, and ice popups.
- Show future freezing guidance as a lighter blue road contour alongside the darker current or recent freezing contour. No schema migration or reauthentication is required.

### 0.1.373 - 2026-11-29

- Make desktop mouse-wheel zoom respond immediately around the pointer. No schema migration or reauthentication is required.

### 0.1.372 - 2026-11-29

- Show Caltrans Angeles Crest postmiles down to tenths at close zoom and reveal surveyed markers on other forest roads sooner. No schema migration or reauthentication is required.

### 0.1.371 - 2026-11-24

- Add Back to overlapping reports when an incident is opened from the map's multi-incident chooser. Returning restores the same choices and focuses the previously selected report on mobile; desktop details offer the same navigation. No schema migration or reauthentication is required.

### 0.1.370 - 2026-11-23

- Show the blue freezing road contour and sample pins whenever the ice warning is visible. Dismissing the warning clears the map highlight; restoring it brings the highlight back. Remove the separate Hide map button. No schema migration or reauthentication is required.

### 0.1.369 - 2026-11-23

- Tapping the freezing warning now highlights the affected road locations directly, without an intermediate details card. The map retains modeled-air and observation-time context in its point popups.
- Keep NWS watches and advisories inline with the map controls, with a compact label when space is tight and a dismiss button that persists for six hours. Current advisories appear before future watches; alert details show the hazard start and end rather than the bulletin expiration. No schema migration or reauthentication is required.

### 0.1.368 - 2026-11-23

- Place NWS alert badges in the top map control row when the map pane has room; keep them on a separate row on narrow phones and compact desktop panes. Shorten long badge text while preserving the full alert in details and accessibility labels.
- Stack temperature retry status below active alerts, keep alert details scrollable on short screens, and shorten the visible Ice label when its map action would clip the text. Compact the connection label on the smallest phones. No schema migration or reauthentication is required.

### 0.1.367 - 2026-11-23

- Extend modeled recent-freezing road guidance from 12 to 48 hours, so the caution can remain after a cold period even when current air temperatures rise slightly above freezing.
- Update the Open-Meteo history request and warning copy to match. The caution still indicates possible lingering ice, not measured pavement conditions. No schema migration or reauthentication is required.

### 0.1.366 - 2026-11-23

- Keep the collapsed Ice warning aligned beside Layers on desktop and mobile, without overlapping the map controls.
- Put Hide map inside the freezing caution when the blue road contour is active, removing the redundant second bar. No schema migration or reauthentication is required.

### 0.1.365 - 2026-11-22

- Extend recent modeled freezing guidance from 6 to 12 hours, including the Open-Meteo hourly history request and map caution copy. This keeps shaded-road caution available through more of the day after an overnight freeze.
- Keep the caution labeled as possible lingering ice, not a measured road-surface condition. No schema migration or reauthentication is required.

### 0.1.364 - 2026-11-22

- Align the collapsed Ice warning chip with Layers, Report, and Locate. Shorten its visible label on narrow phones so all four controls fit.
- Keep NWS advisory banners and expanded details on their own row below the map controls. No schema migration or reauthentication is required.

### 0.1.363 - 2026-11-22

- Collapse a dismissed freezing banner into a compact Ice warning chip. Tap the chip to restore the banner and details immediately while freezing guidance remains active.
- Hide the chip when conditions clear. No schema migration or reauthentication is required.

### 0.1.362 - 2026-11-22

- Draw the freezing road contour above incident pins while keeping incident pins clickable. Keep the snowflake samples above the contour.
- Give freezing sample labels and tap popups a light background, border, and compact width for readability over the map. No schema migration or reauthentication is required.

### 0.1.361 - 2026-11-22

- Trace the freezing contour along detailed OpenStreetMap highway geometry and connect nearby cold samples on the same road, including the Angeles Crest Highway mile 55–65 stretch. Keep the samples visible as separate pins.
- No schema migration or reauthentication is required.

### 0.1.360 - 2026-11-22

- Add a blue road-following contour around modeled freezing samples in the Show on map view. Nearby cold stretches join while gaps remain visible.
- Keep the contour scoped to roughly 1.5 miles on each side of a cold sample and clear it together with the snowflake pins. No schema migration or reauthentication is required.

### 0.1.359 - 2026-11-22

- Add Show on map to freezing caution details. Fit all selected road-temperature samples in view, mark them with snowflake highlights, and clear them with an X.
- Include coordinates and every selected location in the freezing-caution response. The details card stays compact and clarifies that these are modeled air temperatures, not measured pavement or ice.
- No schema migration or reauthentication is required.

### 0.1.358 - 2026-11-22

- Add Share report to community report map popups and My reports. On supported phones it opens the native share sheet; otherwise it copies a direct link.
- Open active shared reports at their map pins with a report-specific link preview. Explain when a linked report has expired or been removed. No schema migration or reauthentication is required.

### 0.1.357 - 2026-11-21

- Let community road reports remain visible for 48 or 72 hours, in addition to the existing shorter choices.
- Allow confirmation handling to respect the selected 72-hour lifetime. No schema migration or reauthentication is required.

### 0.1.356 - 2026-11-21

- Prevent iOS Safari from zooming into community report fields by using 16-pixel form text.
- Hide the mobile incident-list control while the report form or location picker is open so it cannot overlap report actions.
- No schema migration or reauthentication is required.

### 0.1.355 - 2026-11-21

- Add thumbs-up and thumbs-down voting to community road reports. Keep one changeable vote per person per report, prevent owners from voting, and automatically hide reports after three downvotes when downvotes exceed upvotes by two.
- Export successful report creation, voting, removal, and moderation counters plus active-report gauges to Prometheus. Add community-report panels to the checked-in Grafana dashboard.
- Add a `vote` column to existing report confirmations; existing confirmations become thumbs-up votes automatically. No reauthentication is required.

### 0.1.354 - 2026-11-21

- Extend the mobile map into the iPhone safe area to remove the white strip at the bottom, while keeping attribution above the home indicator.
- Give Layers, Report, and Locate the same 44-pixel height and align them on the map's top control row.
- No schema migration or reauthentication is required.

### 0.1.353 - 2026-11-21

- Keep all six community report conditions in an even two-column grid on phones; shorten the Other choice label to fit.
- Show each condition's own symbol on its temporary and posted map pins, and update the temporary pin when the condition changes.
- No schema migration or reauthentication is required.

### 0.1.352 - 2026-11-21

- Highlight and nudge the location step, scroll it into view, and focus its map picker when a road report is submitted without a pin.
- Add Accident / crash as a community report type with a distinct map pin color. These reports remain labeled unverified and expire like other community reports.
- No schema migration or reauthentication is required.

### 0.1.351 - 2026-11-21

- Render community road-report popups as bounded map cards with an opaque surface, readable spacing, a correctly positioned close control, and a matching action button on phones and desktop.
- No schema migration or reauthentication is required.

### 0.1.350 - 2026-11-21

- Add a separate dismiss button to the modeled freezing caution. Remember dismissal for six hours per region, and show the caution again when its status changes or a new freezing period follows a clear interval.
- Let users tap the temporary road-report pin to enter readjustment mode, then tap a new map location or drag the pin into place.
- No schema migration or reauthentication is required.

### 0.1.349 - 2026-11-21

- Put Layers, the compact Report action, and Locate on one map-control row. Place freezing guidance and NWS alerts on separate full-width rows below the controls, with details below their badges. This prevents the warning from sitting behind map buttons on phones.
- Move the Report action away from the bottom incident-list control and shorten its visible label while keeping an accessible full name.
- No schema migration or reauthentication is required.

### 0.1.348 - 2026-11-21

- Dismiss the community report form when tapping outside it or pressing Escape. Keep the separate map pin placement step available while the form is hidden.
- No schema migration or reauthentication is required.

### 0.1.347 - 2026-11-21

- Keep the freezing caution visible when modeled road-location air temperatures were at or below 32°F within the past six hours, even after current air temperatures rise. The warning remains explicitly about possible lingering ice, not measured pavement conditions.
- Redesign the community report form with condition choices and a separate map pin placement step. Keep the map visible while placing and dragging the pin, then confirm the spot before returning to the form.
- Let a submitting browser remove its own active reports with a private report key. Add a My reports view and an owner action in report popups. Give admins a permanent delete action alongside Hide.
- Add the `delete_token_hash` column to `road_reports` automatically at startup. No manual migration or reauthentication is required.

### 0.1.346 - 2026-11-21

- Add a map-top freezing-air caution when fresh road-location estimates are at or below 32°F now or in the next three hours. Label modeled air temperatures separately from NWS alerts and avoid claiming measured pavement ice.
- Let visitors pin short-lived, unverified road-condition reports for ice, water, snow, debris, and other hazards. Choose a 2, 6, 12, or 24-hour visibility window; recent confirmations can extend a report, capped at 48 hours from submission. Add input validation, rate limits, and an admin hide control.
- Add `road_reports` and `road_report_confirmations` tables automatically at startup. No manual migration or reauthentication is required.

### 0.1.345 - 2026-11-19

- Count only nearly coincident incident pins in overlap badges and incident
  choices, so chains of nearby visible pins no longer inflate a badge.
- No schema migration or reauthentication is required.

### 0.1.344 - 2026-11-16

- Keep source badges aligned at the right edge of incident cards, including
  selected and linked reports. Use the card highlight instead of an Open label.
- No schema migration or reauthentication is required.

### 0.1.343 - 2026-11-16

- Keep WildWeb reports in the selected history window after eight hours, but
  display still-listed reports as gray Archived records rather than amber.
- No schema migration or reauthentication is required.

### 0.1.342 - 2026-11-16

- Limit visible WildWeb reports to eight hours after first sighting, collapse
  exact same-time/text duplicates in incident views and counts, and add a
  browser-saved toggle to hide WildWeb map pins and list entries.
- Collapse CHP records with matching locations, nearby dispatch times, and a
  shared substantive detail line in incident views and counts, while retaining
  their source IDs.
- No schema migration or reauthentication is required.

### 0.1.341 - 2026-11-08

- Show incident type, location, report time, and a short traffic-impact detail
  in shared incident link previews. Spell out common CHP collision labels and
  omit unclear dispatch shorthand. Keep generic previews for ordinary map links.
- No schema migration or reauthentication is required.

### 0.1.340 - 2026-11-08

- Center the SIG Alert exclamation mark within its octagon and separate its dot
  from the lower border.
- No schema migration or reauthentication is required.

### 0.1.339 - 2026-11-08

- Give SIG Alerts their own octagon and exclamation map icon, including the icon key.
- No schema migration or reauthentication is required.

### 0.1.338 - 2026-11-07

- Replace the Summary page's long daily bar list with a responsive time trend
  and an expandable table of exact period counts. Add 90-day and 1-year
  windows to Summary while keeping the map and History limits at 30 days.
- No schema migration or reauthentication is required.

### 0.1.337 - 2026-11-05

- Keep newer incident markers above older ones even when their statuses differ.
  Mark overlapping map pins with a count and let users choose among the reports
  in newest-first order on phones and desktop.
- No schema migration or reauthentication is required.

### 0.1.336 - 2026-10-29

- Show a single speed camera location with its normal camera icon at its site coordinate across wide map zoom levels, instead of a moving count-of-one badge. Keep clusters for cells with multiple locations.
- No schema migration or reauthentication is required.

### 0.1.335 - 2026-10-28

- Load ALERTCalifornia camera frames fully before showing them, prevent overlapping 10-second refreshes, and retry failed or stalled first loads without closing the pane. Preserve the previous frame during a refresh.
- No schema migration or reauthentication is required.

### 0.1.334 - 2026-10-28

- Keep the last successful LADOT speed camera snapshot on disk across web restarts, so a transient ArcGIS failure does not leave Los Angeles cameras absent from the map.
- Retry a failed LA camera request automatically, show its retry state in the layer menu, and honor the API's retry interval. Keep each city's camera clusters distinct and reveal Los Angeles camera mounting points at close zoom.
- Expose disk cache restore and write failure metrics. No schema migration or reauthentication is required.

### 0.1.333 - 2026-10-28

- Enlarge the Newcomb's Ranch wood-sign tile and its lettering in the temperature badge, with extra room for the temperature reading and map label placement.
- No schema migration or reauthentication is required.

### 0.1.332 - 2026-10-28

- Replace Newcomb's Ranch's tree temperature badge with a compact wood-sign badge based on its ranch sign.
- Group Glendale, Long Beach, and Malibu speed camera locations with the existing Los Angeles camera clusters at wide map zoom levels; zooming in reveals the individual markers.
- No schema migration or reauthentication is required.

### 0.1.331 - 2026-10-28

- Show the published speed enforcement programs across Los Angeles County on both map views: add nine Glendale corridors and 18 Long Beach corridors, and make the five Malibu sites visible from either region. Mark the newly mapped corridor points as approximate, link each popup to the issuing city's report, and distinguish published locations from confirmed activation.
- No schema migration or reauthentication is required.

### 0.1.330 - 2026-10-27

- Label LADOT's 125 speed camera locations separately from the 246 published camera mounting points. Low-zoom camera groups now count locations; zooming in still shows each published mounting point.
- No schema migration or reauthentication is required.

### 0.1.329 - 2026-10-27

- Group nearby Los Angeles speed cameras at wide map zoom levels, showing a camera warning icon with a count. Clicking a group zooms to individual camera sites. Render only markers near the visible map area and reuse existing markers while panning.
- No schema migration or reauthentication is required.

### 0.1.328 - 2026-10-27

- Serve LADOT speed cameras from a shared web cache, limiting ArcGIS pulls to one refresh per five minutes and preserving recent data during upstream failures. Remove direct browser requests to ArcGIS.
- Export ArcGIS pull, cache, freshness, duration, and camera count metrics and add panels to the checked-in Grafana dashboard.
- No schema migration or reauthentication is required.

### 0.1.327 - 2026-10-27

- Add a speed camera layer to both map views with LADOT's individual planned camera mounting points; the Malibu view also shows approximate Malibu intersections. Los Angeles popups show the published travel direction, street side, and current system status.
- Give fire camera markers the same camera pictogram as speed camera markers, using a blue badge without white and a small rotating pointer that shows viewing direction.
- Show speed cameras as compact yellow warning triangles with a camera symbol inside; live systems use orange.
- No schema migration or reauthentication is required.

### 0.1.326 - 2026-10-22

- Replace the thin motorcycle crash glyph with a fuller motorcycle silhouette
  that reads clearly beside the car crash marker at map size. Keep the matching
  alert badge and add the icon attribution. No schema migration or
  reauthentication is required.

### 0.1.325 - 2026-10-22

- Reposition and resize the motorcycle crash glyph so both wheels fit inside
  the map marker at small sizes. No schema migration or reauthentication is
  required.

### 0.1.324 - 2026-10-22

- Replace the motorcycle crash glyph with the Material Symbols Sharp
  `two_wheeler` silhouette and the same alert badge used on car crashes, so
  both incident markers read as crashes at map size. No schema migration or
  reauthentication is required.

### 0.1.323 - 2026-10-22

- Replace the custom incident map glyphs with a consistent Material Symbols
  Sharp set for crash, motorcycle, hazard, closure, fire, medical, roadwork,
  and other reports; retain the fatality F in a sharp hexagon. Bundle the icon
  license and update the map key. No schema migration or reauthentication is
  required.

### 0.1.322 - 2026-10-22

- Show a motorcycle crash marker when a crash report explicitly mentions a
  motorcycle or standalone `MC` in its summary or dispatch details. Preserve
  the fatality and medical icons. No schema migration or reauthentication is
  required.

### 0.1.321 - 2026-10-22

- Limit archived WildWeb incidents to the selected history window using their
  original report time, so aging out does not extend their visibility by another
  window. Align incident metrics with the list. No schema migration or
  reauthentication is required.

### 0.1.320 - 2026-10-22

- Show modeled snow at road level only when the same forecast hour has
  compatible air temperature and freezing level; convert provider freezing
  levels from feet when needed and align precipitation windows with the hour
  they actually cover. No schema migration or reauthentication is required.

### 0.1.319 - 2026-10-22

- Rebuild the application image with the current Python 3.12 slim base image
  and refreshed runtime dependencies. No schema migration or reauthentication
  is required.

### 0.1.318 - 2026-10-15

- Let visitors dismiss the temperature retry banner for the current page visit
  while automatic retries continue in the background.

### 0.1.317 - 2026-10-13

- Give CHP `1144-Fatality` incidents a distinct F-in-hexagon map icon with a
  stronger letter, and label it in the icon key while preserving status colors.

### 0.1.316 - 2026-10-13

- Stack incident pins by status: active, reported, cleared, then archived;
  selected pins remain above all other incidents.

### 0.1.315 - 2026-10-12

- Replace the crash pictograph with a tilted front-view vehicle and impact burst,
  matching the map marker and icon key.

### 0.1.314 - 2026-10-12

- Simplify the crash pictograph into symmetric vehicle outlines and one clear
  impact mark, removing the tiny wheel dots that crowded map badges.

### 0.1.313 - 2026-10-12

- Raise the mobile incident-list button another 14 pixels above the bottom edge.

### 0.1.312 - 2026-10-12

- Raise the mobile incident-list button slightly above the bottom edge and make
  its label larger and bolder.

### 0.1.311 - 2026-10-10

- Keep touch and wheel scrolling inside the Layers menu from moving or zooming
  the map beneath it.

### 0.1.310 - 2026-10-10

- Replace the roadwork barrier pictograph with a bulldozer in map markers and
  the Layers menu key.

### 0.1.309 - 2026-10-10

- Add an expandable icon and color key to the map Layers menu, showing all
  incident pictographs and explaining active, reported, and cleared or archived
  badge colors. The key shares icon artwork with the map markers.

### 0.1.308 - 2026-10-10

- Keep incident pictographs fully opaque and use only the badge's status palette;
  medical crosses now follow the same active, reported, and cleared colors.
- Let temperature requests finish on slower connections and show the provider's
  retry wait before automatically trying again. Manual retry remains available
  for connection failures.

### 0.1.307 - 2026-10-08

- Center selected incident badges and replace the leftover circular keyboard
  focus outline with a rounded square matching the marker.

### 0.1.306 - 2026-10-08

- Replace plain incident map dots with consistently sized pictograph badges for
  collisions, hazards, closures, fires, medical aid, roadwork, and other incidents.
  Keep status colors and WildWeb aging cues; use a narrower flame and red medical
  cross. No data migration or reauthentication is required.

### 0.1.305 - 2026-10-06

- Keep the desktop incident list within its pane so the final incident can be
  scrolled fully into view below search.

### 0.1.304 - 2026-10-05

- Prevent iPhone Safari from zooming the map when the incident search field is focused.

### 0.1.303 - 2026-10-05

- Condense the mobile incident header by putting status and actions on one row
  and reducing unused space above the title and report time.

### 0.1.302 - 2026-10-05

- Make incident choices at overlapping map markers respond reliably to taps and
  show the full reported date near the top of each incident pane.

### 0.1.301 - 2026-09-30

- Exclude I-210 and nearby city SR-2 freeway incidents from Forest collection,
  map, and history, including incidents already stored.

### 0.1.300 - 2026-09-23

- Keep Archive in the navigation menu and remove the separate header button.

### 0.1.299 - 2026-09-23

- Add Archive to the live map navigation for historical CCRS crashes.

### 0.1.298 - 2026-09-21

- Preserve direct links to incidents older than 30 days while the cached list is
  displayed, allowing the live request to retrieve the linked database record.

### 0.1.297 - 2026-09-21

- Restyle community activity as a cream panel with a muted gold outline and
  accents, while returning the counts to dark green for readability.

### 0.1.296 - 2026-09-21

- Use a warm gold accent for community comment and media activity so it stands
  apart from green incident-state styling.

### 0.1.295 - 2026-09-21

- Blend the incident community-activity callout into its card with a soft fading
  highlight and divider instead of a rigid rectangular block.

### 0.1.294 - 2026-09-21

- Give incident comment and media totals a stronger flat community-activity
  callout with increased contrast and icon size.

### 0.1.293 - 2026-09-21

- Prevent the inactive video player from appearing beside a full-screen comment
  photo, and likewise keep the inactive image hidden for videos.

### 0.1.292 - 2026-09-21

- Open photos and videos attached to incident comments in the same full-screen
  media viewer used for fire-camera imagery.

### 0.1.291 - 2026-09-21

- Restyle incident community counts as emphasized inline metadata without
  button-like borders, backgrounds, shadows, or pill shapes.

### 0.1.290 - 2026-09-21

- Make incident comment and media activity more prominent with compact bordered
  green chips and a high-contrast selected-row treatment.

### 0.1.289 - 2026-09-21

- Show approved comment and submitted-media totals on incident-list rows, using
  one aggregate query per incident payload and live count updates in open details.

### 0.1.288 - 2026-09-21

- Keep map incident markers synchronized with the incident-list search so only
  matching incidents remain visible while a query is active.

### 0.1.287 - 2026-09-19

- Make the incident URL the authoritative selection state so clean map URLs do
  not reopen a previous incident after refresh or browser page restoration.

### 0.1.286 - 2026-09-18

- Improve Summary on mobile with searchable road, type, status, and map-pin
  filters, explicit labeled counts, clearer matching totals, and map links for
  recent results.
- Replace raw report timestamps with compact local date and time labels.

### 0.1.285 - 2026-09-17

- Restore the incident list up/down controls on desktop and mobile, align them to the scrollable list, and base the up control on visible incidents after filtering.

### 0.1.284 - 2026-09-14

- Dismiss an open mobile incident list, incident detail, or camera detail pane
  when the user taps empty map space without dragging, and clear camera selection
  consistently when its detail pane closes.

### 0.1.283 - 2026-09-14

- Fix incident search results so nonmatching cards are actually removed from the
  visible list instead of being restored by the incident card display style.

### 0.1.282 - 2026-09-14

- Make MacBook trackpad pinch zoom respond at a button-like speed in Chromium
  and support Safari's native pinch gesture events without changing touch zoom.

### 0.1.281 - 2026-09-14

- Suspend map drag and pinch handling while incident lists and detail sheets
  animate open, preventing a fast touch from retaining control of the map beneath
  the newly arrived pane.

### 0.1.280 - 2026-09-14

- Limit station calibration to 3.5 miles and exclude modeled points whose
  elevation differs from the station by 250 meters or more, preserving mountain
  elevation effects while smoothing only very local model bias.

### 0.1.279 - 2026-09-14

- Calibrate modeled current temperatures against fresh nearby stations, fading
  corrections over eight miles and by elevation difference so adjacent locations
  such as Chilao and Newcomb's Ranch no longer show implausible model splits.

### 0.1.278 - 2026-09-14

- Keep the Newcomb's Ranch and Rock Store / Old Place temperatures visible as
  priority landmarks, marked with compact evergreen-tree and rock icons.

### 0.1.277 - 2026-09-14

- Remove the ambiguous up/down terrain triangles from temperature readings and
  reduce visible chip dimensions by about 20% while retaining their larger
  invisible interaction target.

### 0.1.276 - 2026-09-14

- Reduce the visual weight and size of temperature chips, and distribute local
  topographic highs and lows across eight geographic cells so useful off-road
  elevation context remains visible throughout each region.

### 0.1.275 - 2026-09-14

- Prioritize measured and off-road terrain readings, add zoom-aware temperature
  spacing, and suppress repeated rounded values across a wider radius so nearby
  duplicate readings no longer overwhelm incidents or map geography.

### 0.1.274 - 2026-09-14

- Move temperature chips just beside their road coordinates with a compact
  matching anchor dot, and split the broad green range so 75–84°F reads amber
  before progressing through orange and red heat bands.

### 0.1.273 - 2026-09-14

- Remove temperature connector arrows and shrink readings into compact color
  chips centered on their exact coordinates; overlapping lower-priority readings
  are omitted instead of being detached from the road.

### 0.1.272 - 2026-09-14

- Replace detached temperature numbers with coordinate-anchored, color-banded
  badges; distinguish modeled terrain highs and lows with compact symbols and
  reserve red tones for temperatures of 95°F and above.

### 0.1.271 - 2026-09-14

- Focus temperature labels on road corridors and retain only a small set of
  elevation-derived topographic highs and lows; clear incident-marker selection
  whenever its detail sheet closes.

### 0.1.270 - 2026-09-14

- Handle Mac trackpad pinch gestures separately from ordinary wheel input so
  Leaflet's wheel-delta sigmoid cannot flatten small pinch movements.

### 0.1.269 - 2026-09-14

- Make MacBook trackpad map zoom substantially more responsive and restore useful
  mile-marker density sooner, including half- and quarter-mile sampling at close
  zoom levels where surveyed source points support it.

### 0.1.268 - 2026-09-14

- Increase desktop trackpad map-zoom responsiveness and replace the fractional
  mile-marker zoom discontinuity with progressively denser 10-, 5-, 2-, and
  1-mile sampling as users zoom closer.

### 0.1.267 - 2026-09-11

- Hide the mobile incident-list drag handle and close button in the desktop
  sidebar, preventing their unstyled native button controls from appearing above
  search.

### 0.1.266 - 2026-09-11

- Hide the obsolete floating incident-list scroll arrows on desktop as well as
  mobile, leaving the standard scrollable list without a stray pill control.

### 0.1.265 - 2026-09-11

- Keep the bottom incident toggle beneath list and detail sheets so it cannot
  briefly appear as a stray button above a pane during transitions or dragging.

### 0.1.264 - 2026-09-11

- Hand a downward incident or camera content scroll directly to the containing
  sheet when the record reaches the top, allowing one continuous gesture to
  scroll and then lower or dismiss the pane.

### 0.1.263 - 2026-09-11

- Rename incident “Copy link” actions to “Share,” opening the native iOS/browser
  share sheet when supported and retaining clipboard copy as the fallback.

### 0.1.262 - 2026-09-11

- Show a compact loading spinner and destination name while switching between
  Forest and Malibu, without restoring the full-map tile reload cover.

### 0.1.261 - 2026-09-11

- Give mobile pane drags exclusive gesture control by suspending map pan and
  pinch handling until incident-list, incident-detail, and camera-detail drags
  finish or cancel.

### 0.1.260 - 2026-09-11

- Let mobile close buttons bypass sheet dragging and avoid persistent touch-hover
  behavior so incident-list, incident-detail, and camera-detail panes close on the
  first tap.

### 0.1.259 - 2026-09-11

- Keep cached map tiles visible during page and tile reloads instead of covering
  the map with a full-frame grey loading shimmer.

### 0.1.258 - 2026-09-11

- Enlarge the close icon and preserve its existing 44-pixel control footprint
  across mobile incident lists, incident details, and camera details.

### 0.1.257 - 2026-09-11

- Reduce mobile map tile memory and defer tile replacement until gestures finish,
  preventing iPhone Safari from flashing blank frames while panning and zooming.

### 0.1.256 - 2026-09-11

- Allow map pinch zooming to begin on incident and camera markers instead of
  swallowing the first touch as a marker-only interaction.
- Reserve enough vertical space for mobile sheet controls so the “← Incidents”
  button cannot overlap or clip the incident and camera content below it.

### 0.1.255 - 2026-09-11

- Preserve finger-tracked positions through every incident-list and detail-sheet
  state transition, preventing release-time jumps when opening, resizing, or closing.

### 0.1.254 - 2026-09-11

- Preserve the finger-tracked detail-sheet height through its closing animation
  so a downward swipe cannot flash or jump upward before dismissal.

### 0.1.253 - 2026-09-11

- Apply the mobile header boundary to incident details and camera details as well
  as the incident list, including their full-height drag positions.

### 0.1.252 - 2026-09-11

- Stop the expanded incident list immediately below the mobile header and remove
  upward drag overshoot that could obscure the header controls.

### 0.1.251 - 2026-09-11

- Replace the crowded phone header counts with a colored connection state and
  poll time, and move active and total incident counts to the map’s browse button.
- Remove the floating incident-list scroll arrows and sequence detail-to-list
  transitions so sheets do not overlap or flash at full-screen height.

### 0.1.250 - 2026-09-11

- Keep incident details at the compact half-height by default, allow an upward
  swipe to settle at full height, and return to compact height on the first
  downward swipe.

### 0.1.249 - 2026-09-10

- Rework the map workspace for phones and desktop with a compact mobile incident
  list, swipeable incident detail sheet, larger marker tap targets, labeled layer
  controls, and responsive layouts that preserve map visibility.
- Add live incident-list search across roads, places, types, status, sources,
  incident numbers, and report details on phones and desktop.
- Preserve mobile incident search and scroll position while moving from results
  to the map card and back, with animated list and detail-sheet transitions.
- Let phone users drag the incident list between closed, browsing, and expanded
  positions, and smoothly reveal the selected marker before showing its card.
- Make the incident detail sheet track the user's finger continuously and ease
  into its compact, expanded, or closed position when released.
- Pin the mobile map workspace to the visible browser edges so dynamic viewport
  changes cannot leave a sticky-looking blank area below the map controls.
- Replace the full-width mobile incident footer with a compact floating browse
  control and anchor incident cards directly to the bottom of the map.
- Put incident updates and camera imagery ahead of administrative metadata,
  enrich compact map cards with time, area, direction, and elevation context,
  and reduce detail-view spacing.
- Open full incident information or camera imagery immediately when a user
  selects a marker or list result; dragging down still provides a compact card.
- Limit automatically opened details to roughly half the phone viewport so the
  selected map location remains visible while details scroll independently.
- Simplify the base-map incident browser into one compact list control with the
  current incident count instead of a split status-and-action pill.
- Pan selected mobile markers after the detail-sheet transition and leave extra
  clearance above the sheet so the incident remains visible on iPhone screens.
- Remove the redundant compact-detail step: close, Escape, and downward drag now
  dismiss details, while Results returns directly to the incident list.
- Keep linked-incident list positioning inside the list scroller so selecting or
  loading an incident cannot shift the entire mobile workspace and expose blank canvas.
- Make the return-to-list action a larger bordered “← Incidents” button consistent
  with the other detail actions.
- Reduce the short-landscape detail sheet to 50% so iPhone landscape retains a
  useful map viewport above the scrollable record.
- Place dense road and elevation temperature readings around their true locations
  with stable collision avoidance and subtle anchor dots when a
  label must move, while retaining the full set of useful readings.
- Use the established Crestmap mountain-and-incident mark in the compact phone
  header and include the latest poll time in its status line.
- Give incident lists and incident details matching close controls, remove the
  redundant reset-view button, and prevent white flashes during sheet transitions.

## Releases

### 0.1.248 - 2026-09-07

- Add relative humidity to modeled and station temperature details, limit recent-rain markers to four hours, and fade them after two hours.

### 0.1.247 - 2026-09-07

- Simplify recent-rain popups to one historical time range, elevation, and modeled amount; fix their end time and suppress coastal advisories on the Forest map.

### 0.1.246 - 2026-09-07

- Extend the subtle recent-rain `WET` context from three to six hours so morning precipitation remains visible around midday.

### 0.1.245 - 2026-09-07

- Show low-confidence modeled precipitation as `RAIN?` and retain modeled rain as a subtle `WET` road marker for three hours after it ends.

### 0.1.244 - 2026-09-07

- Compact temperature popups on phones, retain the six-hour forecast, shorten source notes, and reserve space above the incident-details control.
- Refresh road-weather forecasts and NWS alerts every 15 minutes while their layer is visible, and refresh after returning to the tab or reconnecting.

### 0.1.243 - 2026-09-07

- Document temperature, road-weather forecast, and NWS alert refresh behavior in About, and clarify that the 1–2 minute cadence applies to incident sources.

### 0.1.242 - 2026-09-07

- Expand About-page attribution with OpenSky and OpenStreetMap credits, weather license links, and clearer CHP, forecast, and mile-marker source descriptions.

### 0.1.241 - 2026-09-07

- Stop presenting WildWeb reports as current incidents in browser titles, link previews, header counts, and summary cards; titles now identify active CHP incidents and the history window.

### 0.1.240 - 2026-09-06

- Expand temperature popup forecasts from four to six hours and arrange them as a compact single row on mobile.

### 0.1.239 - 2026-09-06

- Rework temperature details into a clearer mobile-friendly hierarchy with compact hourly forecast cells, grouped location and validity metadata, and shorter source notes.
- Replace misleading request bar gauges with ranked count tables, label Cloudflare request-origin codes accurately, and exclude health and metrics endpoints from the top-path view.

### 0.1.238 - 2026-09-06

- Clarify the changelog structure by separating pending changes from published releases.
- Make the Grafana weather refresh-age panel ignore uninitialized timestamps and
  filter weather panels to the current Prometheus scrape job.
- Remove retained pre-rename series from Grafana graphs, simplify dense weather
  charts, and clarify that request country codes include automated traffic.
- Add a four-hour elevation-aware modeled forecast to temperature popups.

### 0.1.237 - 2026-09-06

- Rename the GitHub repository, container image, service identity, Kubernetes resources,
  Prometheus series, Grafana dashboard, and project references from the legacy
  `chp-live-map` name to `crestmap`.
- Expand the Grafana operations dashboard with temperature and road-weather
  refresh age, failure, provider, cache, duration, and result-count panels.

### 0.1.236 - 2026-09-06

- Show an up control after scrolling beyond the first two incidents and return
  the incident list smoothly to its first item when tapped.

### 0.1.235 - 2026-09-06

- Restore the compact pill shape for NWS advisories and place temperature loading
  or retry status below the map control row so the two states remain readable.

### 0.1.234 - 2026-09-06

- Move NWS advisories into the map control row and reveal the advisory headline,
  affected area, and expiry when tapped.

### 0.1.233 - 2026-09-06

- Distinguish the predicted rain, snow, or ice period from the full forecast
  horizon in road-weather popups.

### 0.1.232 - 2026-09-06

- Add Prometheus metrics and structured logs for temperature and road-weather
  refresh outcomes, upstream providers, cache behavior, latency, freshness,
  station availability, alerts, and rain, snow, and ice result counts.

### 0.1.231 - 2026-09-06

- Raise weather, temperature, and aircraft popup cards above their originating
  map markers so the selected icon remains visible.

### 0.1.230 - 2026-09-06

- Remove completed hourly rain, snow, and ice periods from the map and label a
  forecast window as Now only while that interval is actually underway.

### 0.1.229 - 2026-09-06

- Automatically hand off between Forest and Malibu after a manual map pan
  clearly enters the other region, preserving the map center and zoom.

### 0.1.228 - 2026-09-06

- Extend the bundled offline Malibu basemap along Yerba Buena Road, Little
  Sycamore Canyon Road, and western Mulholland Highway.

### 0.1.227 - 2026-09-06

- Add road-aligned temperature and six-hour hazard forecast samples for Yerba
  Buena Road, Little Sycamore Canyon Road, and western Mulholland Highway.

### 0.1.226 - 2026-09-06

- Close the expanded map layer menu when the user taps elsewhere on the page,
  and support closing it with Escape for keyboard users.

### 0.1.225 - 2026-09-06

- Keep the map layer menu within the mobile map viewport and make its controls
  scrollable when the menu is taller than the available map space.

### 0.1.224 - 2026-09-06

- Remove the redundant Map, Summary, History, and About tab row in favor of the
  navigation menu, and condense map status metadata into shorter lines.
- Remove the scraper timestamp and source from the map header because connection
  health and the view-updated time already communicate the useful status there.
- Preserve the incident-data freshness time in the Online status so users can
  see when the server last confirmed the current snapshot.
- Add an Incidents switch to the map layer menu that hides or restores map pins
  without removing incidents from the list or detail views.
- When incident pins are hidden, reveal only the incident explicitly selected
  from the list so its location remains clear without restoring every pin.

### 0.1.223 - 2026-09-06

- Move map-only overlays into a compact menu on the map, and add a subtle
  elevation-aware six-hour rain, snow, and possible-ice forecast layer using
  Open-Meteo road forecasts and relevant National Weather Service alerts.
- Label ALERTCalifornia views as Fire cameras and use explicit RAIN, SNOW, and
  ICE road labels so forecasts cannot be mistaken for temperature sample dots.
- Keep road-weather labels above mile markers, render forecast details in an
  opaque map card, and show the expected start and end times for each condition.
- Remove redundant floating weather tooltips and present non-contiguous model
  hours as separate approximate periods, using “Now” for the current hour.
- Keep an opened road-weather popup visible while Leaflet pans the map to fit it,
  then resume viewport-based marker placement after the popup closes.

### 0.1.222 - 2026-09-06

- Center the temporary temperature-loading status along the top of the map,
  clear of the incident-details control.

### 0.1.221 - 2026-09-06

- Move the temporary temperature-loading pill above the mobile incident-details
  control so the two statuses do not overlap.

### 0.1.220 - 2026-09-06

- Show a compact map status while the initial temperature request loads, with a
  tap-to-retry error state, while leaving cached readings unobstructed on refresh.

### 0.1.219 - 2026-09-04

- Make station-reading age much clearer: begin fading and greying after 30
  minutes, reach full grey by two hours, and retain the reading through three.

### 0.1.218 - 2026-09-04

- Keep aging weather-station labels fully opaque while continuously shifting
  them from green to grey as their observations approach the cutoff.

### 0.1.217 - 2026-09-04

- Gradually grey and fade measured station temperatures after one hour so their
  visual prominence communicates observation age through the three-hour cutoff.

### 0.1.216 - 2026-09-04

- Keep quality-controlled weather-station readings visible for up to three hours
  between remote-station reports, and retain station labels near incidents.

### 0.1.215 - 2026-09-04

- Add San Bernardino CHP dispatch coverage and recognize the mountain segment of
  Route 2, including `SR2` and Big Pines Highway incident labels.

### 0.1.214 - 2026-09-04

- Make measured weather-station temperatures easier to distinguish with compact,
  opaque green badges and stronger station dots while estimates remain plain text.

### 0.1.213 - 2026-09-04

- Augment modeled air temperatures with fresh, quality-controlled NWS/MADIS
  observations from three Forest and three Malibu stations. Distinguish measured
  readings in map labels and details, and omit missing observations or station
  reports older than 90 minutes.

### 0.1.212 - 2026-09-04

- Keep road-temperature labels visible near incident clusters by using tighter
  road-specific clearance, positioning text away from nearby incident markers,
  and sampling surveyed Forest roads every 2.5 miles.

### 0.1.211 - 2026-09-04

- Keep the regional overview focused on road and named-location air temperatures;
  reveal surrounding terrain samples only after zooming in.

### 0.1.210 - 2026-09-04

- Add elevation-aware air-temperature baselines along Forest and Malibu roads,
  using surveyed Forest mile markers and the map's principal Malibu corridors.
  Prefer road samples over the surrounding terrain grid when labels need thinning.

### 0.1.209 - 2026-09-04

- Retain additional eastern Forest air-temperature samples along Highway 39,
  Glendora Mountain and Ridge Roads, and upper Mount Baldy Road.

### 0.1.208 - 2026-09-04

- Keep priority air-temperature samples at Newcomb's Ranch and between the Rock
  Store and Old Place when normal label spacing thins the surrounding terrain grid.

### 0.1.207 - 2026-09-04

- Distribute air-temperature samples across each region on a staggered terrain
  grid, eliminating broad gaps and avoiding the impression of road temperatures.

### 0.1.206 - 2026-09-04

- Move Open-Meteo attribution from the map footer to the About page while keeping
  source details available in each air-temperature popup.

### 0.1.205 - 2026-09-04

- Add optional, subtle elevation-adjusted temperature estimates to Forest and
  Malibu maps, with model timestamps, source attribution, and incident-first label
  placement. Offset labels beside location dots, identify the layer as Air
  temperature, and show details in opaque popups. Cache Open-Meteo requests
  server-side; support an optional paid API key in DigitalOcean web configuration.
  No database migration is required.
- Exclude local environment files, virtual environments, and workstation
  instructions from Docker build contexts.

- Keep only the primary Analytics destination on the installed Google tag; move
  the duplicate secondary property and empty Analytics account to Trash.

### 0.1.204 - 2026-09-04

- Pass Analytics dimensions and internal/developer flags directly to the tag
  configuration so initial pageviews receive the same context as interactions.

### 0.1.203 - 2026-09-04

- Measure deliberate incident/camera selections, region changes, copied links and
  successful new alert subscriptions with restricted event parameters.
- Stabilize Analytics page titles and omit query strings from reported page URLs;
  disable history-based pageviews, automatic search and form measurement in both
  production streams to keep interactions distinct from document loads.
- Add persistent browser modes for internal/developer traffic and automatically
  label admin views. Keep exclusion filters in Testing in both GA4 properties.
- Label the two Analytics properties Primary and Secondary and register usage
  dimensions in the primary property; document configuration and rollback.

### 0.1.202 - 2026-09-04

- Include the configured Google Analytics tag on Summary, History, and About
  pages as well as the map, restoring consistent pageview coverage.
- Use the Google-provided installation tag in production to restore loading
  and route events to the connected Crestmap Analytics destination.

### 0.1.201 - 2026-09-03

- Fix comment form fields overlapping or extending past the panel edge, and
  keep name and contact inputs aligned when their labels wrap.

### 0.1.200 - 2026-09-02

- Refresh ALERTCalifornia camera metadata while the map is active and when a
  backgrounded tab becomes visible again, preventing live cameras from being
  marked stale based on an old page-load snapshot.
- Open current camera images in a responsive in-app full-screen viewer that
  stays synchronized with automatic image refreshes, with the direct image link
  retained as a fallback.

### 0.1.199 - 2026-09-02

- Added an optional ALERTCalifornia camera layer to the live map. Camera markers
  show their current viewing direction, selection reveals a bounded field-of-view
  fan, and the existing detail panel displays the uncropped current image with
  source attribution and a link to the ALERTCalifornia viewer.
- Added the camera layer toggle to the map menu, separated collocated cameras,
  aligned field-of-view fans with their visible marker dots, and credited
  ALERTCalifornia and UC San Diego on the About page.

### 0.1.198 - 2026-09-02

- Fixed the service worker's Content Security Policy so it can cache the pinned
  unpkg Leaflet assets and successfully activate for cold offline launches.
- Clean up incomplete application-shell caches when installation fails and test
  that the worker policy permits its required external downloads.

### 0.1.197 - 2026-09-01

- Added versioned application-shell caching so the installed app can launch
  after being force-closed while the device is offline.
- Cached the existing pinned unpkg Leaflet JavaScript and CSS without moving
  those files onto Crestmap hosting.
- Registered offline support independently of push-notification availability
  and added a simulated unreachable-origin cold-navigation test.

### 0.1.196 - 2026-09-01

- Added durable last-known incident snapshots for each map region and history
  window, with automatic refresh and recovery when connectivity returns.
- Added explicit online, reconnecting, and offline status with the saved-data
  timestamp instead of relying only on a generic stale-data warning.
- Added a lightweight bundled road-and-boundary basemap for Forest and Malibu so
  incidents, mile markers, and user location remain geographically useful when
  OpenStreetMap raster tiles are unavailable.
- Added offline snapshot, connection-state recovery, and bundled-basemap tests.

### 0.1.195 - 2026-08-31

- Fixed navigation menus being clipped on iPhone; menus now stay within the
  visible viewport and scroll independently when space is limited.

### 0.1.194 - 2026-08-30

- Added a Corners link to the navigation menu for the corner crash-count map.

### 0.1.193 - 2026-08-30

- Added this repository changelog and backfilled its release history.
- Required future agents/contributors to maintain Unreleased entries and move them
  into dated version sections when preparing releases.
- Added configurable rolling admin sessions, an optional 30-day remembered-device
  login, and a sessions page for per-device and all-device revocation.
- Prevented background map polling from renewing admin sessions; only active
  interaction renews normal sessions, with a fixed maximum lifetime.
- Wired session lifetime settings into DigitalOcean Compose and Kubernetes.
- Fixed login-card overflow on narrow phone screens.
- Added persisted, hashed session records. Existing browser logins require one
  fresh sign-in after this database migration; logout now revokes server-side
  access as well as clearing the cookie.

### 0.1.192 - 2026-08-30

- Made location following opt-in on every page load. When geolocation permission
  is already granted, the blue dot updates quietly without moving the map; the
  location button enables centering and follow mode
  ([ce716fa](https://github.com/cajaks2/crestmap/commit/ce716fa5c2291beeab9a9aa8d481229fc4a04864)).

### 0.1.191 - 2026-08-29

- Expanded official mile-marker coverage for GMR, GRR, Highway 39/San Gabriel
  Canyon, and Mount Baldy Road, and displayed every trusted marker at zoom 16+.
- Auto-published new incident comments and approved media by default, with an
  environment switch available to restore pre-publication moderation
  ([426259c](https://github.com/cajaks2/crestmap/commit/426259c6016d8bf5dc8b064a8a58f99542e5549c)).

### 0.1.190 - 2026-08-29

- Added continuously updating browser geolocation, a blue location marker,
  accuracy circle, follow mode, and map-interaction pause behavior
  ([ffd8bb0](https://github.com/cajaks2/crestmap/commit/ffd8bb0)).

### 0.1.189 - 2026-08-28

- Expanded official marker coverage across Angeles Crest, Angeles Forest, Big
  Tujunga, and Upper Big Tujunga
  ([e7419ef](https://github.com/cajaks2/crestmap/commit/e7419ef)).

### 0.1.188 - 2026-08-28

- Added subtle roadway mile-marker overlays with zoom-based sampling
  ([c0b2f46](https://github.com/cajaks2/crestmap/commit/c0b2f46)).
- Included the marker dataset in the production image
  ([908d188](https://github.com/cajaks2/crestmap/commit/908d188)).

### 0.1.187 - 2026-08-25

- Excluded US-101 freeway incidents from Malibu results
  ([f81a209](https://github.com/cajaks2/crestmap/commit/f81a209)).

### 0.1.175-0.1.186 - 2026-08-11 to 2026-08-17

- Added WildWeb/CAANCC as a second incident source with independent collection,
  storage, map display, and conservative source-aware statuses
  ([0cbee0b](https://github.com/cajaks2/crestmap/commit/0cbee0b)).
- Improved descriptions and sorting while keeping WildWeb reports out of CHP
  active counts ([cc5c9af](https://github.com/cajaks2/crestmap/commit/cc5c9af),
  [83dd658](https://github.com/cajaks2/crestmap/commit/83dd658)).
- Distinguished archived and aging WildWeb reports
  ([f4decc2](https://github.com/cajaks2/crestmap/commit/f4decc2),
  [8e84a00](https://github.com/cajaks2/crestmap/commit/8e84a00),
  [4086145](https://github.com/cajaks2/crestmap/commit/4086145)).
- Preserved cleared details and kept the mobile detail cue near the map bottom
  ([1f5cb05](https://github.com/cajaks2/crestmap/commit/1f5cb05),
  [cf28a79](https://github.com/cajaks2/crestmap/commit/cf28a79)).
- Unified CHP/WildWeb metrics and graphed WildWeb response codes
  ([953670f](https://github.com/cajaks2/crestmap/commit/953670f),
  [1f5d8db](https://github.com/cajaks2/crestmap/commit/1f5d8db)).
- Prioritized CHP road locations, scoped Cloudflare caching, and synchronized the
  0.1.186 release ([30647f5](https://github.com/cajaks2/crestmap/commit/30647f5),
  [c97cc07](https://github.com/cajaks2/crestmap/commit/c97cc07),
  [99218e6](https://github.com/cajaks2/crestmap/commit/99218e6)).

### 0.1.164-0.1.174 - 2026-08-07 to 2026-08-09

- Added LASD and LA County Fire rescue-helicopter tracking
  ([38bf844](https://github.com/cajaks2/crestmap/commit/38bf844),
  [66f3c2c](https://github.com/cajaks2/crestmap/commit/66f3c2c)).
- Added recent/current flight trails, then rendered them as one smooth path
  ([3cf994a](https://github.com/cajaks2/crestmap/commit/3cf994a),
  [4cff646](https://github.com/cajaks2/crestmap/commit/4cff646),
  [4de8fba](https://github.com/cajaks2/crestmap/commit/4de8fba)).
- Refined aircraft markers and retained stale positions longer
  ([973049a](https://github.com/cajaks2/crestmap/commit/973049a),
  [b29154c](https://github.com/cajaks2/crestmap/commit/b29154c),
  [06edd1f](https://github.com/cajaks2/crestmap/commit/06edd1f)).
- Refreshed data when the app resumes and reloaded on deployed-version changes
  ([1dc2569](https://github.com/cajaks2/crestmap/commit/1dc2569),
  [a7ae9de](https://github.com/cajaks2/crestmap/commit/a7ae9de)).

### 0.1.148-0.1.163 - 2026-08-06 to 2026-08-07

- Added configurable browser push alerts, device testing, VAPID handling, alert
  controls, installation guidance, header status, and unread badges
  ([f5ad653](https://github.com/cajaks2/crestmap/commit/f5ad653),
  [16c169d](https://github.com/cajaks2/crestmap/commit/16c169d),
  [a951f99](https://github.com/cajaks2/crestmap/commit/a951f99),
  [9263dbb](https://github.com/cajaks2/crestmap/commit/9263dbb),
  [3d93af8](https://github.com/cajaks2/crestmap/commit/3d93af8),
  [a1af5cd](https://github.com/cajaks2/crestmap/commit/a1af5cd),
  [bba04d0](https://github.com/cajaks2/crestmap/commit/bba04d0)).
- Improved iPhone onboarding and mobile navigation
  ([ac3995e](https://github.com/cajaks2/crestmap/commit/ac3995e),
  [c3574eb](https://github.com/cajaks2/crestmap/commit/c3574eb)).
- Added west-Crest filtering, time-sensitive priority, and push metrics
  ([b67d8c4](https://github.com/cajaks2/crestmap/commit/b67d8c4),
  [ced2577](https://github.com/cajaks2/crestmap/commit/ced2577),
  [f8e47d9](https://github.com/cajaks2/crestmap/commit/f8e47d9)).
- Excluded the CA-14 corridor and tightened its cutoff
  ([1185418](https://github.com/cajaks2/crestmap/commit/1185418),
  [3651b4e](https://github.com/cajaks2/crestmap/commit/3651b4e)).

### 0.1.134-0.1.147 - 2026-07-18 to 2026-08-05

- Added moderated public comments and the moderation admin UI
  ([e7c4501](https://github.com/cajaks2/crestmap/commit/e7c4501),
  [7c27df5](https://github.com/cajaks2/crestmap/commit/7c27df5)).
- Added moderator IP visibility, admin sessions, and hidden incident history
  ([e818a23](https://github.com/cajaks2/crestmap/commit/e818a23),
  [26f3e42](https://github.com/cajaks2/crestmap/commit/26f3e42)).
- Added moderated R2 photo/video uploads and new-incident logging
  ([39db8c6](https://github.com/cajaks2/crestmap/commit/39db8c6),
  [e88e42a](https://github.com/cajaks2/crestmap/commit/e88e42a)).
- Preserved comment drafts and refined their incident-detail placement
  ([1ad74be](https://github.com/cajaks2/crestmap/commit/1ad74be),
  [75ccf8e](https://github.com/cajaks2/crestmap/commit/75ccf8e),
  [336bd1f](https://github.com/cajaks2/crestmap/commit/336bd1f)).
- Fixed proxy moderation, contact/header clipping, authenticated routes, and admin
  tab continuity ([62f0f48](https://github.com/cajaks2/crestmap/commit/62f0f48),
  [608ef98](https://github.com/cajaks2/crestmap/commit/608ef98),
  [eef12ec](https://github.com/cajaks2/crestmap/commit/eef12ec),
  [9139b8f](https://github.com/cajaks2/crestmap/commit/9139b8f),
  [dce7437](https://github.com/cajaks2/crestmap/commit/dce7437)).

### 0.1.115-0.1.133 - 2026-06-28 to 2026-07-12

- Migrated the production web app to FastAPI and gunicorn
  ([1650101](https://github.com/cajaks2/crestmap/commit/1650101)).
- Added foothill boundary filtering and a boundary preview
  ([228e1b0](https://github.com/cajaks2/crestmap/commit/228e1b0),
  [0171475](https://github.com/cajaks2/crestmap/commit/0171475)).
- Added summary filters, Malibu road buckets, and daily-chart refinements
  ([bab743e](https://github.com/cajaks2/crestmap/commit/bab743e),
  [926e1d0](https://github.com/cajaks2/crestmap/commit/926e1d0),
  [68736cf](https://github.com/cajaks2/crestmap/commit/68736cf),
  [29484b6](https://github.com/cajaks2/crestmap/commit/29484b6)).
- Added XML freshness tracking and stale-feed fallback
  ([2a7fee8](https://github.com/cajaks2/crestmap/commit/2a7fee8),
  [498c806](https://github.com/cajaks2/crestmap/commit/498c806),
  [9ee9d5b](https://github.com/cajaks2/crestmap/commit/9ee9d5b)).
- Excluded Valley Topanga and north-of-101 Malibu false positives
  ([065424b](https://github.com/cajaks2/crestmap/commit/065424b),
  [107cc07](https://github.com/cajaks2/crestmap/commit/107cc07)).
- Added source-attempt metrics, serialized schema setup, clarified timestamps, and
  reorganized Grafana ([0251450](https://github.com/cajaks2/crestmap/commit/0251450),
  [f381a7b](https://github.com/cajaks2/crestmap/commit/f381a7b),
  [de224dc](https://github.com/cajaks2/crestmap/commit/de224dc),
  [741dc2c](https://github.com/cajaks2/crestmap/commit/741dc2c)).

### 0.1.90-0.1.114 - 2026-06-11 to 2026-06-28

- Promoted Malibu from preview to a public region with viewport, URL, counts, and
  badge support ([363a2c8](https://github.com/cajaks2/crestmap/commit/363a2c8),
  [c70218c](https://github.com/cajaks2/crestmap/commit/c70218c),
  [48cfbe1](https://github.com/cajaks2/crestmap/commit/48cfbe1),
  [07fa1bd](https://github.com/cajaks2/crestmap/commit/07fa1bd)).
- Added XML shadow comparisons and source-aware timings
  ([b0cf5d2](https://github.com/cajaks2/crestmap/commit/b0cf5d2),
  [401a248](https://github.com/cajaks2/crestmap/commit/401a248),
  [7e2bbba](https://github.com/cajaks2/crestmap/commit/7e2bbba),
  [663b593](https://github.com/cajaks2/crestmap/commit/663b593)).
- Added support for bookmarked incidents outside the selected history window
  ([13e04fa](https://github.com/cajaks2/crestmap/commit/13e04fa)).
- Made XML the primary scraper with CAD fallback and reduced redundant detail work
  ([b4e17a0](https://github.com/cajaks2/crestmap/commit/b4e17a0),
  [851acdf](https://github.com/cajaks2/crestmap/commit/851acdf),
  [eb859e8](https://github.com/cajaks2/crestmap/commit/eb859e8),
  [87df166](https://github.com/cajaks2/crestmap/commit/87df166)).
- Added pooled Postgres connections and pool metrics while reducing web-metrics
  overhead ([5c31496](https://github.com/cajaks2/crestmap/commit/5c31496),
  [63232f8](https://github.com/cajaks2/crestmap/commit/63232f8),
  [85d6b84](https://github.com/cajaks2/crestmap/commit/85d6b84)).

### 0.1.64-0.1.89 - 2026-06-07 to 2026-06-11

- Added JSON incident loading plus Summary, History, and About views
  ([e024d38](https://github.com/cajaks2/crestmap/commit/e024d38),
  [f3d76b4](https://github.com/cajaks2/crestmap/commit/f3d76b4)).
- Added Malibu collection, bounds, Ventura coverage, and per-region metrics
  ([4d83110](https://github.com/cajaks2/crestmap/commit/4d83110),
  [495e22b](https://github.com/cajaks2/crestmap/commit/495e22b),
  [6d185a3](https://github.com/cajaks2/crestmap/commit/6d185a3),
  [8679204](https://github.com/cajaks2/crestmap/commit/8679204)).
- Added summary time buckets and weekday labels
  ([8ed173c](https://github.com/cajaks2/crestmap/commit/8ed173c),
  [990f362](https://github.com/cajaks2/crestmap/commit/990f362)).
- Refined selected markers and repaired Leaflet positioning
  ([2329e99](https://github.com/cajaks2/crestmap/commit/2329e99),
  [98c7c5b](https://github.com/cajaks2/crestmap/commit/98c7c5b),
  [3cef35b](https://github.com/cajaks2/crestmap/commit/3cef35b),
  [277cbd1](https://github.com/cajaks2/crestmap/commit/277cbd1)).
- Expanded forest matching while constraining Highway 39, Mount Wilson, coordinate
  bounds, La Tuna, and other false positives
  ([c428a45](https://github.com/cajaks2/crestmap/commit/c428a45),
  [2bfd757](https://github.com/cajaks2/crestmap/commit/2bfd757),
  [bdeb922](https://github.com/cajaks2/crestmap/commit/bdeb922),
  [22a2b3c](https://github.com/cajaks2/crestmap/commit/22a2b3c),
  [8232aa5](https://github.com/cajaks2/crestmap/commit/8232aa5),
  [be2f091](https://github.com/cajaks2/crestmap/commit/be2f091)).

### 0.1.32-0.1.63 - 2026-05-31 to 2026-06-07

- Added DigitalOcean Compose deployment, health checks, backups, and a long-running
  metrics-enabled scraper ([3549ce5](https://github.com/cajaks2/crestmap/commit/3549ce5),
  [61a5f48](https://github.com/cajaks2/crestmap/commit/61a5f48),
  [58d17f0](https://github.com/cajaks2/crestmap/commit/58d17f0),
  [da15f61](https://github.com/cajaks2/crestmap/commit/da15f61)).
- Added search/JSON-LD/social metadata, analytics hooks, and the `crestmap.us`
  canonical domain ([b27fe40](https://github.com/cajaks2/crestmap/commit/b27fe40),
  [deab2d2](https://github.com/cajaks2/crestmap/commit/deab2d2),
  [d08448d](https://github.com/cajaks2/crestmap/commit/d08448d),
  [56dd674](https://github.com/cajaks2/crestmap/commit/56dd674),
  [f0d3778](https://github.com/cajaks2/crestmap/commit/f0d3778)).
- Added remembered refresh controls, scraper metrics, and richer sharing metadata
  ([05b7e18](https://github.com/cajaks2/crestmap/commit/05b7e18),
  [4144610](https://github.com/cajaks2/crestmap/commit/4144610)).
- Improved mobile layout, details cues, sharing, refresh cadence, security headers,
  and iOS map behavior ([377a475](https://github.com/cajaks2/crestmap/commit/377a475),
  [424ced3](https://github.com/cajaks2/crestmap/commit/424ced3),
  [0d037ef](https://github.com/cajaks2/crestmap/commit/0d037ef),
  [1c290db](https://github.com/cajaks2/crestmap/commit/1c290db)).

### 0.1.0-0.1.31 - 2026-05-31

- Created the CHP scraper, live map, detail view, coordinate parsing, and Leaflet
  presentation ([db249de](https://github.com/cajaks2/crestmap/commit/db249de),
  [decd923](https://github.com/cajaks2/crestmap/commit/decd923),
  [539d808](https://github.com/cajaks2/crestmap/commit/539d808),
  [e310a35](https://github.com/cajaks2/crestmap/commit/e310a35)).
- Added Kubernetes scraper/web separation, pushed images, ECS logging, and ingress
  ([12c4e7d](https://github.com/cajaks2/crestmap/commit/12c4e7d),
  [d9fbaab](https://github.com/cajaks2/crestmap/commit/d9fbaab),
  [9c31695](https://github.com/cajaks2/crestmap/commit/9c31695),
  [1a74014](https://github.com/cajaks2/crestmap/commit/1a74014)).
- Added tests, deployment automation, history presets, deep links, stale-data
  checks, full detail sections, and database resource limits
  ([ef04517](https://github.com/cajaks2/crestmap/commit/ef04517),
  [b3bb4cc](https://github.com/cajaks2/crestmap/commit/b3bb4cc),
  [37c6d97](https://github.com/cajaks2/crestmap/commit/37c6d97),
  [763e368](https://github.com/cajaks2/crestmap/commit/763e368),
  [1304c05](https://github.com/cajaks2/crestmap/commit/1304c05),
  [e5e592b](https://github.com/cajaks2/crestmap/commit/e5e592b),
  [b7896ae](https://github.com/cajaks2/crestmap/commit/b7896ae)).
- Extended history to 72 hours and refined filtering, mobile interactions, cards,
  cache behavior, logging, and scraper politeness
  ([4c1a5d3](https://github.com/cajaks2/crestmap/commit/4c1a5d3),
  [440f2a0](https://github.com/cajaks2/crestmap/commit/440f2a0),
  [004dc0c](https://github.com/cajaks2/crestmap/commit/004dc0c),
  [cc18d27](https://github.com/cajaks2/crestmap/commit/cc18d27),
  [2f096cc](https://github.com/cajaks2/crestmap/commit/2f096cc)).

The complete ungrouped history remains available in
[GitHub's commit log](https://github.com/cajaks2/crestmap/commits/main/).
