# Navachakra

A demo waste marketplace for urban India. This project runs entirely on your laptop with Python 3 and a browser. No cloud account or package download is needed to run it.

## Start on Windows

Extract the ZIP to a folder on your Desktop. Open that folder, type cmd into File Explorer's address bar and press Enter. Run:

    start-navachakra.bat

Open http://127.0.0.1:8000 in your browser. Keep CMD open while using the website. Stop it with Ctrl+C.

Alternatively run:

    py build.py
    py -m http.server 8000 --bind 127.0.0.1 --directory public

If Python is missing, install Python 3 from python.org. Use python instead of py if needed.

## Continue development

Open this folder as a local project in your editor or local Codex app. Read PROJECT_CONTEXT.md for the agreed requirements.

Edit src/template.html and run py build.py to rebuild public/index.html. Refresh your browser after rebuilding.

src/font.woff2 and src/lucide.min.js are embedded into the generated page for offline use. The generated public/index.html can also be opened directly in a normal browser.

## Demo data

Households, collectors, prices and credentials are simulated. Activity is stored in browser localStorage. There is no database, authentication service, payment service or live messaging server.

Your activity on the earlier cloud preview is stored in that browser origin and is not transferred by this project archive. The local demo starts with sample data.

See PROJECT_CONTEXT.md for outstanding production work.

Choose a demo profile on the welcome page and select Continue. Scroll down for milestones. Sign out in the dashboard footer to return.
