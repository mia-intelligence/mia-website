// Calendrier de l'Avent : le lecteur YouTube (sans cookies) ne se charge qu'au clic.
document.querySelectorAll('.short-avent').forEach(function (bouton) {
  bouton.addEventListener('click', function () {
    var id = bouton.getAttribute('data-video');
    var cadre = document.createElement('iframe');
    cadre.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0';
    cadre.title = bouton.querySelector('img').alt;
    cadre.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    cadre.allowFullscreen = true;
    var bloc = document.createElement('div');
    bloc.className = 'short-avent';
    bloc.appendChild(cadre);
    bouton.replaceWith(bloc);
  });
});
