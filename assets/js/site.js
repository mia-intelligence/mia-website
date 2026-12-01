(function () {
  'use strict';
  var doc = document;
  var reglages = window.MIA_REGLAGES || {};
  doc.documentElement.classList.add('js');

  function tous(sel, racine) { return Array.prototype.slice.call((racine || doc).querySelectorAll(sel)); }
  function suivre(nom, libelle) {
    if (typeof window.gtag === 'function') {
      window.gtag('event', nom, { event_category: 'conversion', event_label: libelle || doc.title });
    }
  }

  /* ---------- Menu ---------- */
  var burger = doc.querySelector('.burger');
  var menu = doc.getElementById('menu');
  if (burger && menu) {
    burger.addEventListener('click', function () {
      var ouvert = menu.classList.toggle('ouvert');
      burger.setAttribute('aria-expanded', ouvert ? 'true' : 'false');
    });
  }
  var sous = doc.querySelector('.a-sous-menu');
  if (sous) {
    var bouton = sous.querySelector('button');
    bouton.addEventListener('click', function (e) {
      e.stopPropagation();
      var ouvert = sous.classList.toggle('ouvert');
      bouton.setAttribute('aria-expanded', ouvert ? 'true' : 'false');
    });
    doc.addEventListener('click', function (e) {
      if (!sous.contains(e.target)) { sous.classList.remove('ouvert'); bouton.setAttribute('aria-expanded', 'false'); }
    });
    doc.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { sous.classList.remove('ouvert'); bouton.setAttribute('aria-expanded', 'false'); }
    });
  }

  /* ---------- Vidéo du haut de page ---------- */
  var video = doc.querySelector('.hero-video');
  if (video && window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    video.pause();
    video.removeAttribute('autoplay');
    video.parentNode.removeChild(video);
  }

  /* ---------- Sélecteur de secteur ---------- */
  var zone = doc.querySelector('[data-secteurs]');
  if (zone) {
    var mot = zone.querySelector('[data-mot-cle]');
    var phrase = zone.querySelector('[data-phrase]');
    var defaut = { mot: mot.textContent, phrase: phrase.textContent };
    var pastilles = tous('.pastille-secteur', zone);
    var CLE = 'mia-secteur';
    var lire = function () { try { return window.localStorage.getItem(CLE); } catch (e) { return null; } };
    var ecrire = function (v) { try { if (v) { window.localStorage.setItem(CLE, v); } else { window.localStorage.removeItem(CLE); } } catch (e) { /* stockage indisponible */ } };
    var appliquer = function (id, animer) {
      var choix = null;
      pastilles.forEach(function (p) {
        var actif = p.getAttribute('data-secteur') === id;
        p.setAttribute('aria-pressed', actif ? 'true' : 'false');
        if (actif) { choix = p; }
      });
      mot.textContent = choix ? choix.getAttribute('data-mot') : defaut.mot;
      phrase.textContent = choix ? choix.getAttribute('data-texte') : defaut.phrase;
      if (animer) {
        [mot, phrase].forEach(function (el) { el.classList.remove('apparait'); void el.offsetWidth; el.classList.add('apparait'); });
      }
    };
    pastilles.forEach(function (p) {
      p.addEventListener('click', function () {
        var id = p.getAttribute('data-secteur');
        var nouveau = p.getAttribute('aria-pressed') === 'true' ? null : id;
        ecrire(nouveau);
        appliquer(nouveau, true);
      });
    });
    var memorise = lire();
    if (memorise) { appliquer(memorise, false); }
  }

  /* ---------- Onglets de la méthode MIA CAM ---------- */
  var onglets = tous('.onglet-cam');
  if (onglets.length) {
    var activer = function (onglet, focus) {
      onglets.forEach(function (o) {
        var actif = o === onglet;
        o.setAttribute('aria-selected', actif ? 'true' : 'false');
        o.tabIndex = actif ? 0 : -1;
        var panneau = doc.getElementById(o.getAttribute('aria-controls'));
        panneau.hidden = !actif;
        if (actif) { panneau.classList.remove('apparait'); void panneau.offsetWidth; panneau.classList.add('apparait'); }
      });
      if (focus) { onglet.focus(); }
    };
    onglets.forEach(function (o, i) {
      o.addEventListener('click', function () { activer(o, false); });
      o.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
          e.preventDefault();
          var pas = e.key === 'ArrowRight' ? 1 : -1;
          activer(onglets[(i + pas + onglets.length) % onglets.length], true);
        }
      });
    });
    activer(onglets[0], false);
  }

  /* ---------- Abonnement « Mon IA, ma boîte » ---------- */
  var fenetre = doc.getElementById('abonnement');
  if (fenetre) {
    var caseCgv = fenetre.querySelector('input[type="checkbox"]');
    var payer = fenetre.querySelector('.payer');
    var lien = (reglages.lienPaiementAbonnement || '').trim();
    var majPayer = function () {
      var ok = caseCgv.checked;
      payer.setAttribute('aria-disabled', ok ? 'false' : 'true');
      payer.classList.toggle('inactif', !ok);
      if (ok) { payer.setAttribute('href', lien || '/contact/'); } else { payer.removeAttribute('href'); }
    };
    caseCgv.addEventListener('change', majPayer);
    payer.addEventListener('click', function (e) {
      if (!caseCgv.checked) { e.preventDefault(); return; }
      suivre('clic_abonnement', 'Mon IA, ma boîte');
    });
    tous('.ouvrir-abonnement').forEach(function (b) {
      b.addEventListener('click', function (e) {
        e.preventDefault();
        caseCgv.checked = false;
        majPayer();
        if (typeof fenetre.showModal === 'function') { fenetre.showModal(); } else { fenetre.setAttribute('open', ''); }
      });
    });
    tous('.fermer-abonnement', fenetre).forEach(function (b) {
      b.addEventListener('click', function () { if (typeof fenetre.close === 'function') { fenetre.close(); } else { fenetre.removeAttribute('open'); } });
    });
    fenetre.addEventListener('click', function (e) { if (e.target === fenetre && typeof fenetre.close === 'function') { fenetre.close(); } });
    majPayer();
  }

  /* ---------- Formulaire « Nous écrire » ---------- */
  var formulaire = doc.getElementById('formulaire-contact');
  if (formulaire) {
    var retour = doc.getElementById('retour-formulaire');
    var adresse = (reglages.adresseFormulaire || '').trim();
    formulaire.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!formulaire.reportValidity()) { return; }
      var donnees = new FormData(formulaire);
      suivre('envoi_formulaire', 'Contact');
      if (adresse) {
        fetch(adresse, { method: 'POST', body: donnees, headers: { Accept: 'application/json' } })
          .then(function (r) {
            if (!r.ok) { throw new Error('envoi'); }
            formulaire.reset();
            retour.textContent = formulaire.getAttribute('data-merci');
          })
          .catch(function () { retour.textContent = formulaire.getAttribute('data-erreur'); });
      } else {
        var lignes = [];
        tous('[data-libelle]', formulaire).forEach(function (champ) {
          if (champ.value) { lignes.push(champ.getAttribute('data-libelle') + ' : ' + champ.value); }
        });
        window.location.href = 'mailto:contact@mia-intelligence.com?subject=' +
          encodeURIComponent(formulaire.getAttribute('data-objet')) + '&body=' + encodeURIComponent(lignes.join('\n'));
      }
    });
  }

  /* ---------- Test en cinq questions (Capsule n° 6) ---------- */
  var test = doc.querySelector('.checklist');
  var resultats = doc.querySelector('.resultats');
  if (test && resultats) {
    var cases = tous('input[type="checkbox"]', test);
    var majTest = function () {
      var n = cases.filter(function (c) { return c.checked; }).length;
      var touche = cases.some(function (c) { return c.checked; });
      tous('li', resultats).forEach(function (li) {
        var dedans = touche && n >= Number(li.getAttribute('data-min')) && n <= Number(li.getAttribute('data-max'));
        li.classList.toggle('actif', dedans);
      });
    };
    cases.forEach(function (c) { c.addEventListener('change', majTest); });
  }

  /* ---------- Mesure des clics sur la réservation ---------- */
  tous('a[data-rdv]').forEach(function (a) {
    a.addEventListener('click', function () { suivre('clic_rdv', a.getAttribute('data-rdv')); });
  });
})();
