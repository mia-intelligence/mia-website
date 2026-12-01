(function () {
  'use strict';
  // Adresse qui reçoit la demande et déclenche l'envoi du récap du workshop.
  var ADRESSE_RECAP = 'https://hook.eu1.make.com/6wkcb4ny1ukmn0u7idmwshowesn0wkee';
  var formulaire = document.getElementById('recap-form');
  if (!formulaire) { return; }
  var message = document.getElementById('recap-message');
  var bouton = document.getElementById('recap-submit');
  formulaire.addEventListener('submit', function (e) {
    e.preventDefault();
    var email = document.getElementById('recap-email').value.trim();
    bouton.disabled = true;
    // Envoi en formulaire simple : cela évite la requête de contrôle que ce service ne traite pas.
    fetch(ADRESSE_RECAP, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded;charset=UTF-8' },
      body: new URLSearchParams({
        email: email,
        consentement_rgpd: 'oui',
        date: new Date().toISOString(),
        source: 'Workshop AIM Marseille 2026 — mia-intelligence.com/aim'
      }).toString()
    }).then(function () {
      if (typeof window.gtag === 'function') {
        window.gtag('event', 'recap_aim_email', { event_category: 'conversion', event_label: 'Récap workshop AIM' });
      }
      formulaire.reset();
      message.textContent = formulaire.getAttribute('data-merci');
    }).catch(function () {
      message.textContent = formulaire.getAttribute('data-erreur');
    }).then(function () { bouton.disabled = false; });
  });
})();
