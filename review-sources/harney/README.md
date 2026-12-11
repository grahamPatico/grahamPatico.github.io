# Harney Partners website

## Open the site

Open `dist/index.html` in a browser. Navigation uses relative paths, so the site works from an extracted folder and on a static web host. The standalone review export combines the same pages and their local images in one HTML file for email.

## Make an edit

| Change | Source |
| --- | --- |
| Update an advisor, role, phone, or bio | Their JSON file in `content/people/` |
| Add or edit an engagement | One JSON file per case in `content/cases/` |
| Update a service | Its file in `content/services/` |
| Publish a new insight summary | Add an entry to `content/insights/` |
| Add a link to an older publication | `content/archive.json` |
| Update office details | `content/offices.json` |
| Change the homepage introduction or main navigation | `data/site.json` |
| Change the shared header or footer | `templates/layout.html` |
| Edit the homepage layout or featured engagement | `templates/home.html` and the selected case slug in `scripts/build.py` |
| Change colors, spacing, or typography | The variables at the top of `styles/site.css` |
| Replace a photograph | `assets/images/` |

To add an entry, copy a file of the same type and change its fields. The `slug` sets its URL and must be unique. Keep the slug when renaming an existing entry so shared links keep working. Use the `excerpt` for the directory summary and `body` for the detail page. The body accepts trusted editorial HTML such as paragraphs, headings, and lists. Paste plain text in the remaining text fields. The optional `order` field sorts a directory from the lowest number first. On the homepage the first three insights appear in that order.

To replace an advisor photo, save a WebP in `assets/images/people/` using the final part of the profile slug as its filename. If a local file is missing, the template uses the published image URL from that advisor’s record. Keep a source URL with each record so editors can check names, roles, and claims against the firm’s publication.

## Rebuild, check, and share

Run these commands from this folder with Python 3.9 or later. They use the standard library.

```sh
python3 scripts/build.py
python3 scripts/check.py
python3 scripts/review.py Harney-Partners-Review.html
```

The build regenerates the HTML in `dist/`. The checker verifies that the homepage reaches every generated page and that all internal file links, fragments, and image paths resolve. Open the generated review file in a browser to review changes. For deployment, upload the contents of `dist/` to a static host.

## Review-specific behavior

The contact button opens the firm’s existing contact form. Phone, email, directions, and original-publication links open their normal destinations. Archive entries open the original publication. The review includes a search-engine exclusion, a design-review footer, and case and article summaries. Before replacing a production website, confirm the content with the firm, review the final contact and subscription workflows, and map redirects from existing URLs.

## Image credits

- The architectural hero is a generated illustration.
- The Chicago photograph is by [Dmitry Kropachev](https://unsplash.com/photos/5Hy-QAKV0to).
- The printing photograph is by [Bank Phrom](https://unsplash.com/photos/Tzm3Oyu_6sk).
- The metal foundry photograph is by [Joseph Grieveson](https://unsplash.com/photos/JU_kGp-qiKI).
- The Harney Partners wordmark and advisor portraits identify the firm and its team. Portrait source URLs are recorded with each advisor. Logo reference is the [published event asset](https://static.swapcard.com/public/images/3385a70a2f834ffeb73d6e6b7454d46e.jpeg).

## Public review

The review is published under `/harney` on Graham Patterson's portfolio host. The source is in `review-sources/harney/` in that repository. The generated pages are in `harney/`. To prepare a new release, run the build and check commands above, then run the following command with an empty output folder. Replace the repository's generated `harney/` contents with the result and commit both the source edits and generated changes. The homepage displays executive-team profiles directly from the people directory.

```sh
python3 scripts/publish_folder.py public-build https://graham-patterson.vercel.app/harney
```

Each service record includes the visitor situation shown in the services directory. Optional `example` and `advisor` fields reference existing slugs. The build uses these references for case-study links and related advisor profiles. Featuring an advisor signals relevant experience and makes no claim that the advisor led that case.

Highlighted engagements use the case record’s `brief_headline` and `brief_link`. Select homepage cases in `data/site.json`; link each to its practice via the service record’s `example` or `additional_examples`. The case page reads the practice advisor’s current contact details from the advisor profile.
