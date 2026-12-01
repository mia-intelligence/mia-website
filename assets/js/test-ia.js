(function () {
  'use strict';
  var racine = document.querySelector('[data-test]');
  if (!racine) { return; }
  var dims = JSON.parse(document.getElementById('donnees-test').textContent);
  var niveaux = JSON.parse(document.getElementById('niveaux-test').textContent);
  var reponses = dims.map(function (d) { return d.questions.map(function () { return null; }); });
  var courant = 0;

  function el(role) { return racine.querySelector('[data-role="' + role + '"]'); }
  function ecran(nom) {
    Array.prototype.forEach.call(racine.querySelectorAll('[data-ecran]'), function (e) { e.hidden = e.getAttribute('data-ecran') !== nom; });
    racine.scrollIntoView();
  }
  function creer(balise, classe, texte) {
    var e = document.createElement(balise);
    if (classe) { e.className = classe; }
    if (texte !== undefined) { e.textContent = texte; }
    return e;
  }
  function suivre(nom) { if (typeof window.gtag === 'function') { window.gtag('event', nom, { event_category: 'test_ia' }); } }
  var boutonSuite = racine.querySelector('[data-action="suite"]');
  var boutonRetour = racine.querySelector('[data-action="retour"]');

  function majSuite() {
    boutonSuite.disabled = reponses[courant].some(function (r) { return r === null; });
  }

  function afficher(i) {
    courant = i;
    var d = dims[i];
    el('etape').textContent = 'Dimension ' + (i + 1) + ' / ' + dims.length;
    el('compte').textContent = 'Question ' + (i * 3 + 1) + ' sur 18';
    el('avance').style.width = Math.round(i / dims.length * 100) + '%';
    el('numero').textContent = d.num;
    el('theme').textContent = d.titre;
    el('description').textContent = d.desc;
    var zone = el('questions');
    zone.textContent = '';
    d.questions.forEach(function (q, qi) {
      var carte = creer('div', 'question-test');
      var groupe = creer('fieldset');
      groupe.appendChild(creer('legend', '', q.text));
      q.options.forEach(function (o, oi) {
        var label = creer('label');
        var radio = creer('input');
        radio.type = 'radio';
        radio.name = 'q-' + i + '-' + qi;
        radio.checked = reponses[i][qi] === oi;
        radio.addEventListener('change', function () { reponses[i][qi] = oi; majSuite(); });
        label.appendChild(radio);
        label.appendChild(creer('span', '', o.text));
        groupe.appendChild(label);
      });
      carte.appendChild(groupe);
      zone.appendChild(carte);
    });
    boutonRetour.style.visibility = i === 0 ? 'hidden' : 'visible';
    boutonSuite.textContent = boutonSuite.getAttribute(i === dims.length - 1 ? 'data-fin' : 'data-suite');
    majSuite();
    ecran('questions');
  }

  function resultat() {
    var scores = dims.map(function (d, i) {
      return reponses[i].reduce(function (somme, r, qi) { return somme + d.questions[qi].options[r].score; }, 0);
    });
    var total = scores.reduce(function (a, b) { return a + b; }, 0);
    var niveau = niveaux.filter(function (n) { return total <= n[0]; })[0];
    el('score').textContent = total;
    el('niveau').textContent = niveau[1];
    el('commentaire').textContent = niveau[2];
    var details = el('details');
    details.textContent = '';
    dims.forEach(function (d, i) {
      var carte = creer('div', 'carte detail-test');
      carte.appendChild(creer('h4', 'titre-3', d.titre));
      carte.appendChild(creer('p', 'note-sur', scores[i] + ' / 12'));
      var piste = creer('div', 'piste');
      var barre = creer('span');
      barre.style.width = Math.round(scores[i] / 12 * 100) + '%';
      piste.appendChild(barre);
      carte.appendChild(piste);
      carte.appendChild(creer('p', '', d.notes[scores[i] <= 4 ? 0 : scores[i] <= 8 ? 1 : 2]));
      details.appendChild(carte);
    });
    ecran('resultat');
    suivre('test_termine');
  }

  racine.addEventListener('click', function (e) {
    var action = e.target.getAttribute && e.target.getAttribute('data-action');
    if (action === 'demarrer') { suivre('test_demarre'); afficher(0); }
    if (action === 'retour' && courant > 0) { afficher(courant - 1); }
    if (action === 'suite' && !boutonSuite.disabled) { if (courant < dims.length - 1) { afficher(courant + 1); } else { resultat(); } }
    if (action === 'recommencer') {
      reponses = dims.map(function (d) { return d.questions.map(function () { return null; }); });
      ecran('intro');
    }
  });
})();
