// Images work as direct links without JavaScript; the viewer adds keyboard navigation.
const galleryLinks = [...document.querySelectorAll('[data-gallery-image]')];
const viewer = document.querySelector('.gallery-viewer');
let galleryIndex = 0;
let galleryTrigger;
function showGalleryImage(index) {
  galleryIndex = (index + galleryLinks.length) % galleryLinks.length;
  const link = galleryLinks[galleryIndex];
  const image = viewer.querySelector('[data-gallery-full]');
  image.src = link.href;
  image.alt = link.querySelector('img').alt;
  viewer.querySelector('#gallery-position').textContent = `${galleryIndex + 1} / ${galleryLinks.length}`;
}
if (viewer && typeof viewer.showModal === 'function') {
  galleryLinks.forEach((link, index) => link.addEventListener('click', event => {
    event.preventDefault(); galleryTrigger = link; showGalleryImage(index); viewer.showModal();
  }));
  viewer.querySelector('[data-gallery-close]').addEventListener('click', () => viewer.close());
  viewer.querySelector('[data-gallery-prev]').addEventListener('click', () => showGalleryImage(galleryIndex - 1));
  viewer.querySelector('[data-gallery-next]').addEventListener('click', () => showGalleryImage(galleryIndex + 1));
  viewer.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault(); showGalleryImage(galleryIndex + (event.key === 'ArrowLeft' ? -1 : 1));
    }
  });
  viewer.addEventListener('click', event => { if (event.target === viewer) viewer.close(); });
  viewer.addEventListener('close', () => galleryTrigger?.focus());
}
// Load hosted video players only after the visitor chooses to play them.
document.querySelectorAll('[data-video-src]').forEach(slot => {
  slot.querySelector('button').addEventListener('click', () => {
    const url = new URL(slot.dataset.videoSrc);
    if (!['www.youtube.com', 'www-ccv.adobe.io'].includes(url.hostname)) return;
    const player = document.createElement('iframe');
    player.src = url.href;
    player.title = slot.dataset.videoTitle;
    player.allow = 'fullscreen; picture-in-picture';
    player.allowFullscreen = true;
    slot.replaceChildren(player);
    player.focus();
  });
});
