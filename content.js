// Liste der deutschen Fragewörter
const questionWords = [
  'wer', 'wie', 'was', 'wo', 'wann', 'warum', 'weshalb', 'wieso',
  'welche', 'welcher', 'welches', 'welchem', 'welchen',
  'wohin', 'woher', 'woran', 'wodurch', 'womit', 'wofür',
  'wogegen', 'weswegen', 'inwieweit', 'inwiefern', 'wieviel',
  'wieviele', 'wozu', 'wovor', 'worauf', 'worin', 'woraus',
  'worüber', 'worunter', 'wobei', 'wovon'
];

/**
 * Prüft, ob ein Text mit einem Fragewort beginnt
 */
function startsWithQuestionWord(text) {
  const trimmedText = text.trim();
  if (!trimmedText) return false;

  // Erstes Wort extrahieren (bis zum ersten Leerzeichen oder Satzzeichen)
  const firstWord = trimmedText.split(/[\s,.!?;:]+/)[0].toLowerCase();

  return questionWords.some(qWord => firstWord === qWord);
}

/**
 * Erstellt einen Pill/Chip für die Überschrift
 */
function createQuestionPill() {
  const pill = document.createElement('span');
  pill.className = 'question-heading-pill';
  pill.textContent = '?';
  pill.title = 'Diese Überschrift beginnt mit einem Fragewort';
  return pill;
}

/**
 * Verarbeitet eine Überschrift
 */
function processHeading(heading) {
  // Bereits verarbeitete Überschriften überspringen
  if (heading.classList.contains('question-heading-processed')) {
    return;
  }

  const headingText = heading.textContent;

  if (startsWithQuestionWord(headingText)) {
    // Markiere als verarbeitet
    heading.classList.add('question-heading-processed');

    // Füge die Hervorhebungs-Klasse hinzu
    heading.classList.add('question-heading-highlight');

    // Erstelle und füge den Pill hinzu
    const pill = createQuestionPill();
    heading.insertBefore(pill, heading.firstChild);
  }
}

/**
 * Findet und verarbeitet alle Überschriften auf der Seite
 */
function processAllHeadings() {
  const headings = document.querySelectorAll('h1, h2, h3, h4, h5, h6');
  headings.forEach(processHeading);
}

// Initialisierung: Verarbeite vorhandene Überschriften
processAllHeadings();

// Beobachte DOM-Änderungen für dynamisch hinzugefügte Überschriften
const observer = new MutationObserver((mutations) => {
  mutations.forEach((mutation) => {
    mutation.addedNodes.forEach((node) => {
      if (node.nodeType === Node.ELEMENT_NODE) {
        // Prüfe, ob der hinzugefügte Knoten selbst eine Überschrift ist
        if (node.matches && node.matches('h1, h2, h3, h4, h5, h6')) {
          processHeading(node);
        }

        // Prüfe auf Überschriften innerhalb des hinzugefügten Knotens
        if (node.querySelectorAll) {
          const headings = node.querySelectorAll('h1, h2, h3, h4, h5, h6');
          headings.forEach(processHeading);
        }
      }
    });
  });
});

// Starte die Beobachtung
observer.observe(document.body, {
  childList: true,
  subtree: true
});
