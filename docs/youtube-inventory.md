# YouTube inventory

The workflow **YouTube inventory** reads the public uploads of @AmanaAktien using the repository secret YOUTUBE_API_KEY. It runs daily at 05:17 UTC, manually and after changes to its implementation. It has read-only repository permissions and cannot modify channel content. The key is passed only to Google's API through a request header.

The run summary lists the seven supplied IDs plus four existing IDs, with official titles and dates. The inventory artifact includes public metadata (title, description, duration, available thumbnail, embeddability) and candidate matches. It expires after seven days. The script checks the channel ID, public status, title and original publication date where known. Ambiguous matches remain unassigned.

This is the read-only discovery phase: it deliberately does not change public HTML, publish API descriptions, create new articles or mark VideoObject records verified. After reviewing the first successful result, integrate the confirmed IDs into existing editorial pages; ensure privacy/consent for external thumbnails and embedded players, and validate the video sitemap. Do not copy the API key into JS, HTML, logs or artifacts. Public API keys do not provide access to full captions or private analytics.

Official documentation:
- https://developers.google.com/youtube/data/reference/rest/v3/channels/list
- https://developers.google.com/youtube/data/reference/rest/v3/playlistItems/list
- https://developers.google.com/youtube/data/reference/rest/v3/videos/list
- https://developers.google.com/search/docs/appearance/video
