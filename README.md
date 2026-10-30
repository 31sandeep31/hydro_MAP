# Hydro Nepal (hydro.sandeepkafle.com.np)

Static site: no server code, no build step on the host.

## Rebuild
    python tools/build_data.py   # data/ -> site/data (tags province/district, simplifies boundaries)
    python tools/build_site.py   # site/data -> HTML pages, sitemap.xml, robots.txt
Requires Python 3 + `shapely`. To refresh from DoED, replace `data/doed_projects_raw.json`, then rebuild.

## Preview
    cd site && python -m http.server 8000   # open http://localhost:8000

## Deploy
Upload the contents of `site/` to the document root of the `hydro` subdomain (cPanel: create subdomain
`hydro.sandeepkafle.com.np`, upload via File Manager/FTP). Works on Netlify / Cloudflare Pages / GitHub Pages too
(add a CNAME for `hydro`). Backlinks to https://sandeepkafle.com.np are in the header, footer and every page.
Change `SITE`/`MAIN`/`OWNER` at the top of `tools/build_site.py` if needed.

## Deploy on Vercel
Static site, no build step. `vercel.json` sets `outputDirectory` to `site`; `.vercelignore` keeps the 181 MB `data/` and `tools/` out of the upload.

    npm i -g vercel
    vercel            # preview
    vercel --prod     # production

Or push the project to GitHub and import it in the Vercel dashboard (Framework: Other; leave build/install commands empty).
Then Project -> Settings -> Domains -> add `hydro.sandeepkafle.com.np` and create the CNAME it shows (`cname.vercel-dns.com`) at your DNS host.
Rebuild locally (`python tools/build_data.py && python tools/build_site.py`) and redeploy when the data changes; `site/` is committed output.
