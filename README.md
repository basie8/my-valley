# My valley

Three living landscapes and a front page to choose between them. The whole site is in `public/` (no build step).

- `/` front page
- `/bushveld/` The Bushveld, a South African safari valley
- `/cape/` The Cape Shore, seven Cape Town beaches
- `/winter/` The Winter Valley

Every push to `main` deploys to Cloudflare Pages (project `my-valley`) through `.github/workflows/deploy.yml`.
It needs one repository secret, `CLOUDFLARE_API_TOKEN_VALLEY`, with Account > Cloudflare Pages: Edit.

Sound credits are in the footer of each valley. Fonts: Alegreya and Alegreya Sans (SIL Open Font License).

## Search

`python3 scripts/seo.py` (after `scripts/assemble.py`) writes titles, descriptions, structured data, readable text, `sitemap.xml` and `llms.txt`. Every deploy notifies Bing, Yandex, Seznam and Naver through IndexNow (`scripts/indexnow.py`).
