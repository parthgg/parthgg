// "Find your race photos" section for the Furever Youth marathon page.
// Paste this component into the marathon page file and render <RacePhotos />
// right after the "How it works" section. Styles: race-photos.css.

// Set this to the event link from the Face Search admin page once the portal is online.
const PHOTOS_URL = "https://photos.fureveryouth.in/e/YOUR-EVENT-LINK";

const photoSteps = [
  { number: "01", title: "Sign in", description: "Open the gallery and sign in with your Google account." },
  { number: "02", title: "Take a selfie", description: "One quick selfie. We match it only against this run's photos and videos." },
  { number: "03", title: "Download", description: "See every photo and video moment you're in, and download them all at once." },
];

export function RacePhotos() {
  return (
    <section className="race-photos" id="photos">
      <div className="container race-photos-layout">
        <div className="race-photos-copy">
          <p className="section-label">✦ Race-day photos</p>
          <h2 className="display section-title-wide">
            Ran with us? Find <em>every photo of you.</em>
          </h2>
          <p className="race-photos-lead">
            Hundreds of runners, one selfie. Our face-search gallery finds your photos and
            video moments from 20 December in seconds, no scrolling through thousands of pictures.
          </p>
          <div className="race-photos-actions">
            <a href={PHOTOS_URL} target="_blank" rel="noreferrer" className="btn btn-primary race-photos-btn">
              Find my photos →
            </a>
            <a href={PHOTOS_URL} target="_blank" rel="noreferrer" className="btn btn-outline">
              Browse all photos
            </a>
          </div>
          <p className="race-photos-note">
            Your selfie is never stored. Face data is used only to find your photos and is deleted after 90 days.
          </p>
        </div>
        <div className="donate-card race-photos-card">
          {photoSteps.map((s) => (
            <div className="race-photos-step" key={s.number}>
              <div className="step-num">{s.number}</div>
              <div>
                <h3>{s.title}</h3>
                <p>{s.description}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
