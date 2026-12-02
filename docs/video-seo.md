# Video-SEO: redaktionelle Checkliste

Die Seite video-analysen.html ist eine Sammlung externer YouTube-Links, keine Watch Page. Sie nutzt CollectionPage und ItemList. Keine Video-Sitemap für reine Linklisten.

Für jedes geplante Video einzeln anhand von YouTube Studio oder öffentlich zugänglichen Originaldaten prüfen:
- Video-ID und Kanalzugehörigkeit, Wiedergabe/Einbettbarkeit.
- Tatsächlicher Titel, Beschreibung, Veröffentlichungsdatum mit Zeitzone (ISO 8601).
- Erreichbares Thumbnail und tatsächliche Laufzeit (ISO 8601).
- Eigenständige, hilfreiche Zusammenfassung aus dem Video; keine erfundenen Aussagen oder Halal-Einstufungen.
- Eigene kanonische Watch Page, Video als Hauptinhalt, zugänglicher Player mit Datenschutzhinweis und geprüftem Einwilligungskonzept.
- VideoObject mit name, description, thumbnailUrl, uploadDate, embedUrl und optional duration; Angaben müssen zum sichtbaren Inhalt passen.
- Video-Sitemap erst für tatsächlich veröffentlichte geeignete Watch Pages: loc, video:title, video:description, video:thumbnail_loc, video:player_loc.
- Nach Veröffentlichung Google URL-Prüfung und Videoindexierung kontrollieren. Kein Anspruch auf Video-Rich-Results.

Offizielle Dokumentation:
https://developers.google.com/search/docs/appearance/video?hl=de
https://developers.google.com/search/docs/appearance/structured-data/video
https://developers.google.com/search/docs/crawling-indexing/sitemaps/video-sitemaps

## Generator
Die vier Video-Unterseiten sind vorläufig noindex. Originaldaten in `data/videos.json` ergänzen, passende sichtbare Watch Page und VideoObject erstellen und erst nach Prüfung `verified: true` setzen. `python3 scripts/generate_video_sitemap.py` ausführen und die erzeugte XML gemeinsam committen. Erst dann in Search Console einreichen. Bei null verifizierten Videos wird bewusst keine leere Sitemap publiziert.
