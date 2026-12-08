(() => {
  const cfg = window.SINGE_FM_CONFIG || {};
  const audio = document.getElementById('radio-audio');
  const play = document.getElementById('play-button');
  const icon = document.getElementById('play-icon');
  const status = document.getElementById('stream-status');
  const volume = document.getElementById('volume');
  const title = document.getElementById('track-title');
  const artist = document.getElementById('track-artist');
  audio.volume = Number(volume.value);
  document.getElementById('year').textContent = new Date().getFullYear();
  title.textContent = cfg.stationName || 'Singe FM';
  artist.textContent = 'Flux radio en direct';

  play.addEventListener('click', async () => {
    if (!cfg.streamUrl || cfg.streamUrl.includes('REMPLACER-PAR-LE-FLUX')) {
      status.textContent = 'Configure le lien Caster.fm dans config.js';
      return;
    }
    if (!audio.paused) { audio.pause(); return; }
    if (!audio.src) audio.src = cfg.streamUrl;
    status.textContent = 'Connexion au direct…';
    try { await audio.play(); }
    catch (e) { status.textContent = 'Lecture impossible : vérifie le flux Caster.fm.'; }
  });
  volume.addEventListener('input', () => { audio.volume = Number(volume.value); });
  audio.addEventListener('playing', () => { icon.textContent = 'Ⅱ'; play.setAttribute('aria-label','Mettre en pause'); status.textContent = 'Tu écoutes Singe FM'; });
  audio.addEventListener('pause', () => { icon.textContent = '▶'; play.setAttribute('aria-label','Écouter'); status.textContent = 'Lecture en pause'; });
  audio.addEventListener('waiting', () => { status.textContent = 'Mise en mémoire tampon…'; });
  audio.addEventListener('error', () => { status.textContent = 'Flux indisponible. Réessaie dans un instant.'; });
})();
