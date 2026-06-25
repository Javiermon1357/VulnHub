export function getUniqueValues(labs, selector) {
  return [...new Set(labs.flatMap((lab) => selector(lab) || []).filter(Boolean))].sort();
}

export function filterLabs(labs, filters) {
  const query = filters.query.trim().toLowerCase();
  return labs.filter((lab) => {
    const haystack = [lab.name, lab.category, lab.description, lab.language, lab.framework, ...(lab.tags || []), ...(lab.owasp || [])]
      .join(' ')
      .toLowerCase();
    const matchesQuery = !query || haystack.includes(query);
    const matchesCategory = !filters.category || lab.category === filters.category;
    const matchesDifficulty = !filters.difficulty || lab.difficulty?.includes(filters.difficulty);
    const matchesOwasp = !filters.owasp || lab.owasp?.includes(filters.owasp);
    const matchesLanguage = !filters.language || lab.language === filters.language;
    const matchesState = !filters.state || lab.state === filters.state;
    return matchesQuery && matchesCategory && matchesDifficulty && matchesOwasp && matchesLanguage && matchesState;
  });
}

export function difficultyLabel(value) {
  return {
    easy: 'Fácil',
    medium: 'Medio',
    hard: 'Difícil',
    exam: 'Modo examen'
  }[value] || value;
}
