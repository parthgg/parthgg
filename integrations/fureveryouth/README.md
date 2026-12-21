# Adding "Find your race photos" to fureveryouth.in/marathon.html

The live marathon page is a React (Vite) page. Its source isn't in this repo, so add these two files to the website's code:

1. Copy `race-photos.css` into the site's styles. Either add its contents to the main CSS file, or import it in the marathon page: `import "./race-photos.css";`.
2. Copy the `RacePhotos` component from `RacePhotos.jsx` into the marathon page file, the one that renders "From sign-up to finish line.".
3. Render `<RacePhotos />` right after the "How it works" `<section className="how">…</section>`, inside the page's `<>…</>` fragment.
4. Set `PHOTOS_URL` at the top of the component to the guest link shown on the event's admin page in the Face Search portal, for example `https://photos.fureveryouth.in/e/marathon-2026-ab12cd`.
5. Optional: add a "Photos" link to the menu that points to `/marathon.html#photos`.
6. Deploy (push to the branch Vercel builds from).

The section uses only the site's existing classes and colour variables (`btn btn-primary`, `donate-card`, `section-label`, `display`, `step-num`, `--yellow-soft`, `--mint-dark`, …), so it matches the rest of the page.
