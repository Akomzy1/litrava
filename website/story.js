// One native scroll track for manual navigation and optional playback.
(() => {
  const root = document.querySelector('main');
  const panel = document.querySelector('#panel');
  const spacer = root.querySelector('[data-sc-spacer]');
  const legs = [...root.querySelectorAll('[data-sc-segment]')];
  const captions = [...root.querySelectorAll('.caption')];
  const chapters = [...document.querySelectorAll('.chapters button')];
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const pointer = matchMedia('(pointer: fine)');
  const playback = document.querySelector('#playback');
  const trail = document.querySelector('.trail');
  const bright = document.querySelector('.bright');
  const beacon = document.querySelector('.beacon');
  const weights = legs.map(leg => Number(leg.dataset.scW));
  const last = legs.length - 1;
  const stops = weights.map((_, i) => weights.slice(0, i).reduce((a,b) => a+b, 0));
  const length = stops[last] + weights[last];
  const seam = Number(root.dataset.scSeam);
  const clamp = value => Math.min(1, Math.max(0, value));
  const smooth = value => clamp(value) ** 2 * (3 - 2 * clamp(value));
  const engine = window.ScrollCraft?.mount(document);
  if (!engine) spacer.style.height = (length + 1) * 100 + 'vh';

  // Direct media URLs support the file:// preview as well as HTTP. Keep the
  // video inside the same Scroll Craft lens as the poster and route.
  const template = document.querySelector('#diesel-motion');
  const video = template.content.querySelector('video');
  function loadTerminal() {
    if (video.isConnected || motion.matches) return;
    video.muted = true;
    template.replaceWith(video);
    const source = matchMedia('(max-width: 760px), (pointer: coarse)').matches
      ? video.dataset.mobile : video.dataset.desktop;
    video.addEventListener('loadedmetadata', schedule);
    video.addEventListener('loadeddata', () => {
      video.classList.add('ready');
      schedule();
    });
    video.addEventListener('seeked', schedule);
    video.addEventListener('error', () => video.classList.remove('ready'));
    // Static preview servers may not implement HTTP range requests.
    if (source.startsWith('data:') || location.protocol === 'file:') {
      video.src = source;
      video.load();
      return;
    }
    fetch(source)
      .then(response => {
        if (!response.ok) throw new Error('Terminal video unavailable');
        return response.blob();
      })
      .then(blob => {
        video.src = URL.createObjectURL(blob);
        video.load();
      })
      .catch(() => video.classList.remove('ready'));
  }

  function seekTerminal(progress) {
    if (!video.duration || video.seeking || video.error) return;
    const target = progress * (video.duration - 1/24);
    if (Math.abs(target - video.currentTime) > 1/48) video.currentTime = target;
  }

  let current = -1;
  let frame = 0;
  let playing = false;
  let elapsed = 0;
  let lastTime = 0;
  let x = 0, y = 0, targetX = 0, targetY = 0;
  const duration = 32000;
  const distance = () => Math.max(1, spacer.offsetHeight - innerHeight);

  function schedule() {
    if (!frame) frame = requestAnimationFrame(draw);
  }

  function setPlaying(value) {
    playing = value;
    lastTime = 0;
    playback.querySelector('use').setAttribute('href', value ? '#pause' : '#play');
    const label = value ? 'Pause journey' : 'Play journey';
    playback.querySelector('.play-label').textContent = label;
    playback.setAttribute('aria-label', label);
    if (playing) schedule();
  }

  function pause() {
    if (playing) setPlaying(false);
  }

  function activate(index) {
    if (current === index) return;
    legs.forEach((leg, i) => leg.classList.toggle('is-current', index === i));
    document.querySelectorAll('nav [data-go]').forEach(b => b.classList.toggle('here', Number(b.dataset.go) === index));
    const restorePlayback = document.activeElement === playback;
    const restoreChapter = captions.some(section => section.contains(document.activeElement));
    current = index;
    root.dataset.chapter = index;
    captions[index].querySelector('.actions').append(playback);
    captions.forEach((section, i) => {
      section.inert = index !== i;
      section.classList.toggle('active', index === i);
      if (index === i) chapters[i].setAttribute('aria-current', 'step');
      else chapters[i].removeAttribute('aria-current');
    });
    if (restorePlayback) playback.focus({preventScroll: true});
    else if (restoreChapter) chapters[index].focus({preventScroll: true});
    document.querySelector('#next').ariaLabel = index === last ? 'Back to diesel' : 'Next chapter';
  }

  // Points are in the same coordinate space as the four photographic masters.
  // The curve follows the terminal lane, the gas vessel, the near lane, then the nacelle.
  const curves = [
    [[973,599],[1100,617],[1216,649],[1292,687],[1356,719],[1390,768],[1411,849]],
    [[912,636],[1116,653],[1232,593],[1349,503],[1466,413],[1610,309],[1781,233]],
    [[910,223],[976,299],[1051,385],[1128,485],[1210,592],[1300,716],[1396,853]]
  ];

  function point(index, progress) {
    if (index === last) {
      const angle = Math.PI * (.36 + 1.82 * progress);
      return [1424 + 263 * Math.cos(angle), 392 + 277 * Math.sin(angle)];
    }
    const points = curves[index];
    const start = progress < .5 ? 0 : 3;
    const t = progress * 2 - start / 3;
    const s = 1 - t;
    return [0,1].map(axis =>
      s ** 3 * points[start][axis] + 3 * s * s * t * points[start+1][axis] +
      3 * s * t * t * points[start+2][axis] + t ** 3 * points[start+3][axis]
    );
  }

  const samples = legs.map((_, index) =>
    Array.from({length: 121}, (_, k) => point(index, k / 120))
  );

  function drawRoute(mix, local) {
    // Measure the cropped image inside the transformed lens so the stroke stays registered at any crop.
    const planes = [];
    legs.forEach((leg, i) => {
      if (!mix[i]) return;
      const rect = leg.querySelector('img').getBoundingClientRect();
      const scale = Math.max(rect.width / 1923, rect.height / 818);
      const focus = parseFloat(getComputedStyle(leg.querySelector('img')).objectPosition) / 100;
      planes.push({
        points: samples[i], weight: mix[i], scale,
        left: rect.left + (rect.width - 1923 * scale) * focus,
        top: rect.top + (rect.height - 818 * scale) / 2
      });
    });
    const points = samples[0].map((_, k) => {
      let u = 0, v = 0;
      for (const plane of planes) {
        const [a,b] = plane.points[k];
        u += plane.weight * (plane.left + plane.scale * a);
        v += plane.weight * (plane.top + plane.scale * b);
      }
      return [u,v];
    });
    const walk = .43 + .22 * local[0] - .10 * local[1] - .25 * local[2] + .55 * smooth(local[last]);
    const step = walk * 120;
    const k = Math.floor(step);
    const tip = points[k].map((a, axis) => a + (points[k+1][axis] - a) * (step-k));
    const path = points.map(([a,b]) => a.toFixed(1) + ' ' + b.toFixed(1));
    trail.setAttribute('d', 'M' + path.join('L'));
    const tail = Math.max(0, k - Math.round(19 + 76 * local[last]));
    bright.setAttribute('d', 'M' + path.slice(tail, k+1).join('L') + 'L' + tip.join(' '));
    beacon.setAttribute('transform', 'translate(' + tip.join(' ') + ')');
  }

  function draw(time) {
    frame = 0;
    if (playing) {
      if (lastTime) elapsed += Math.min(80, time - lastTime);
      lastTime = time;
      scrollTo({top: distance() * clamp(elapsed / duration), behavior: 'instant'});
      if (elapsed >= duration) setPlaying(false);
      else schedule();
    }
    const pos = clamp(scrollY / distance()) * length;
    const index = stops.findLastIndex(stop => pos >= stop);
    activate(index);
    const blends = stops.map((stop,i) => i ? smooth((pos - stop) / seam + .5) : 1);
    if (!engine) {
      legs.forEach((leg,i) => leg.style.opacity = blends[i]);
    }
    const local = stops.map((stop, i) => clamp((pos - stop) / weights[i]));

    if (motion.matches) return;
    if (pos <= stops[1] + seam / 2) seekTerminal(local[0]);
    x += (targetX - x) * .12;
    y += (targetY - y) * .12;
    if (Math.abs(targetX - x) + Math.abs(targetY - y) > .025) schedule();
    root.style.setProperty('--px', x + 'px');
    root.style.setProperty('--py', y + 'px');

    drawRoute(blends.map((v,i) => v - (blends[i+1] ?? 0)), local);
  }

  function go(index) {
    pause();
    if (panel.open) panel.close();
    const target = index === 0 ? 0 : index === last ? length : stops[index] + weights[index] * .42;
    scrollTo({top: distance() * target / length, behavior: motion.matches ? 'instant' : 'smooth'});
  }

  playback.onclick = () => {
    if (playing) return pause();
    elapsed = scrollY >= distance() - 1 ? 0 : duration * scrollY / distance();
    setPlaying(true);
  };
  document.querySelector('#previous').onclick = () => go((current + last) % legs.length);
  document.querySelector('#next').onclick = () => go((current + 1) % legs.length);
  document.addEventListener('click', event => {
    const link = event.target.closest('[data-go]');
    if (link && (!link.matches('.service-trigger') || link.getAttribute('aria-expanded') === 'true')) go(Number(link.dataset.go));
    if (event.target.closest('[data-dialog]')) pause();
  });
  addEventListener('pointermove', event => {
    if (!pointer.matches || motion.matches || panel.open) return;
    targetX = (event.clientX / innerWidth - .5) * Math.min(22, innerWidth * .022);
    targetY = (event.clientY / innerHeight - .5) * Math.min(14, innerHeight * .02);
    schedule();
  }, {passive:true});
  for (const event of ['wheel', 'touchmove']) addEventListener(event, pause, {passive:true});
  addEventListener('keydown', event => {
    if (event.target !== playback || ![' ', 'Enter'].includes(event.key)) pause();
  });
  document.addEventListener('visibilitychange', pause);
  for (const event of ['scroll', 'resize', 'pageshow']) addEventListener(event, schedule, {passive:true});
  function preferences() {
    pause();
    loadTerminal();
    playback.hidden = motion.matches;
    playback.setAttribute('aria-label', 'Play journey');
    schedule();
  }
  motion.addEventListener('change', preferences);
  preferences();
})();
