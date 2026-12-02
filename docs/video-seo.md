# Video-SEO

Der tägliche YouTube-Import erzeugt eine eigenständige Wiedergabeseite pro öffentlichem Video. Redaktionelle Artikel bleiben unverändert und werden von der Videoseite verlinkt. Nur öffentliche, einbettbare Videos mit gültigem Datum, Thumbnail, Titel und positiver Laufzeit werden in die Video-Sitemap aufgenommen. Nicht geeignete Videos bleiben als noindex-Steckbrief im Archiv.

Die aus der API erzeugte Datei data/watch-videos.json dient der reproduzierbaren XML- und Schema-Prüfung. Das Sitemap-XML wird zusammen mit den Wiedergabeseiten veröffentlicht. Die alte Video-Sitemap bleibt bis zum ersten erfolgreichen Import gültig. Neue Videos werden täglich verarbeitet. Kein API-Schlüssel im Repository.

Datenschutz: YouTube-Player werden weiterhin erst nach Klick geladen, externe Vorschaubilder bereits davor. Google empfiehlt für die Videoindexierung Player ohne notwendige Nutzerinteraktion. Daher ist die tatsächliche Videoindexierung trotz Sitemap und Schema nicht garantiert. Kein User-Agent-Trick, keine automatische Einwilligung. Siehe https://developers.google.com/search/docs/appearance/video?hl=de .

Search Console: bestehende video-sitemap.xml behalten; URL-Prüfung und Videoindexierungsbericht verwenden. Keine Behauptung, dass alle eingereichten Videos indexiert sind. Die statische Prüfung ersetzt keinen Google-Render-Test.
