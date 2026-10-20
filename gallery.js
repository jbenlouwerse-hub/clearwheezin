'use strict';
(async () => {
  const mount = document.querySelector('[data-gallery]');
  const status = document.querySelector('[data-gallery-status]');
  const dialog = document.querySelector('.gallery-dialog');
  const image = dialog.querySelector('[data-large]');
  const caption = dialog.querySelector('[data-caption]');
  let photos = [], current = 0, returnFocus;
  const element = (tag, text, className) => {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (className) node.className = className;
    return node;
  };
  const credit = photo => photo.photographer ? `Photo: ${photo.photographer}` : '';
  const show = index => {
    current = (index + photos.length) % photos.length;
    const photo = photos[current];
    image.src = photo.large; image.alt = photo.alt;
    image.width = photo.width; image.height = photo.height;
    caption.textContent = [`${photo.year} · ${photo.position} of ${photo.total}`, photo.caption, credit(photo)].filter(Boolean).join(' — ');
  };
  dialog.querySelector('[data-close]').addEventListener('click', () => dialog.close());
  dialog.querySelector('[data-prev]').addEventListener('click', () => show(current - 1));
  dialog.querySelector('[data-next]').addEventListener('click', () => show(current + 1));
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener('close', () => {
    image.removeAttribute('src'); document.body.style.overflow = ''; returnFocus?.focus();
  });
  dialog.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') { event.preventDefault(); show(current - 1); }
    if (event.key === 'ArrowRight') { event.preventDefault(); show(current + 1); }
  });
  let touchX;
  image.addEventListener('touchstart', event => { touchX = event.changedTouches[0].clientX; }, { passive: true });
  image.addEventListener('touchend', event => {
    const delta = event.changedTouches[0].clientX - touchX;
    if (Math.abs(delta) > 50) show(current + (delta < 0 ? 1 : -1));
  }, { passive: true });
  try {
    const response = await fetch('gallery-manifests/index.json');
    if (!response.ok) throw new Error('Gallery index unavailable');
    const { years } = await response.json();
    const groups = await Promise.all(years.map(async year => {
      const result = await fetch(year.manifest);
      if (!result.ok) throw new Error(`Gallery ${year.year} unavailable`);
      return result.json();
    }));
    for (const group of groups.sort((a, b) => b.year - a.year)) {
      if (!group.images.length) continue;
      const section = element('section', '', 'gallery-year');
      const heading = element('h2', `${group.year} Gallery`);
      heading.id = `gallery-${group.year}`; section.setAttribute('aria-labelledby', heading.id);
      section.append(heading, element('p', `${group.images.length} photographs`));
      const grid = element('div', '', 'gallery-grid');
      const more = element('button', 'Load more photographs', 'button secondary load-more');
      more.type = 'button'; more.setAttribute('aria-label', `Load more ${group.year} photographs`);
      let rendered = 0;
      const offset = photos.length;
      photos.push(...group.images.map((photo, index) => ({ ...photo, year: group.year, position: index + 1, total: group.images.length })));
      const addBatch = () => {
        const batch = group.images.slice(rendered, rendered + 24);
        batch.forEach((photo, index) => {
          const figure = element('figure', '', 'gallery-item');
          const link = element('a', '', 'gallery-link'); link.href = photo.large;
          link.setAttribute('aria-label', `Open ${group.year} photograph ${rendered + index + 1}${photo.caption ? ': ' + photo.caption : ''}`);
          const thumbnail = element('img');
          Object.assign(thumbnail, { src: photo.thumbnail, alt: photo.alt, loading: 'lazy', decoding: 'async', width: photo.thumbnailWidth, height: photo.thumbnailHeight });
          const photoIndex = offset + rendered + index;
          link.addEventListener('click', event => {
            event.preventDefault(); returnFocus = link; show(photoIndex);
            dialog.showModal(); document.body.style.overflow = 'hidden'; dialog.querySelector('[data-close]').focus();
          });
          link.append(thumbnail); figure.append(link);
          const label = [photo.caption, credit(photo)].filter(Boolean).join(' — ');
          if (label) figure.append(element('figcaption', label)); grid.append(figure);
        });
        rendered += batch.length; more.hidden = rendered >= group.images.length;
      };
      more.addEventListener('click', () => {
        const firstNew = grid.children.length; addBatch(); grid.children[firstNew]?.querySelector('a').focus();
      });
      addBatch(); section.append(grid, more); mount.append(section);
    }
    status.textContent = photos.length ? '' : 'Photographs will appear here when galleries are added.';
  } catch (error) {
    status.textContent = 'The photographs could not be loaded. Please refresh the page or try again later.';
    console.error(error);
  }
})();
