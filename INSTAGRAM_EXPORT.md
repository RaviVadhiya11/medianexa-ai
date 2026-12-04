# Authorized Instagram export
This is an opt-in direct MP4 download path, not an arbitrary public-post scraper. It uses a professional creator/business account via Meta's Instagram API with Unified Login and instagram_basic permission, subject to Meta approval and terms.
1. Create/configure your Meta app with Unified Login and connect the authorized professional account. Use the token generated for the assigned Instagram asset and verify its scope.
2. Store its access token and numeric Instagram user ID as Render secrets IG_EXPORT_ACCESS_TOKEN and IG_EXPORT_USER_ID. Never commit tokens.
3. Set IG_EXPORT_CODES to a comma-separated list of public post/Reel shortcodes the creator explicitly permits visitors to download. Do not include private or restricted content. Revoke consent by removing the shortcode.
4. Set IG_GRAPH_VERSION to the supported version (default v27.0).
5. Verify with a creator-owned Reel. The resolver scans up to 250 recent media entries, returns the original authorized MP4 up to 100 MB, and stops on permissions or provider errors.
The backend uses graph.facebook.com for Unified Login. No arbitrary URLs are fetched by the backend, only Meta API and known Meta media CDN hosts. No cookies, private accounts, proxy bypass, watermark removal or arbitrary YouTube extraction.
Keep private preview on until verified. Other platforms still use official export options. Actual provider access and live download remain untested until valid credentials are available.
