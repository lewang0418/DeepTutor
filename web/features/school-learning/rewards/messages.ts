export const en = {
  today: 'Today',
  heading: 'My achievements',
  onGoal: 'Achievements on this skill',
  total: 'Experience points',
  points: '{{points}} XP',
  gain: '+10 XP',
  improvement: 'I solved it independently',
  improvementReason:
    'You used help earlier. You solved a new problem on this skill without a maths hint.',
  correction: 'I explained my correction',
  correctionReason: 'You fixed a mistake and explained how to compare parts of equal wholes.',
  recall: 'You passed the recall check after {{days}} days.',
  empty: 'Your achievements and how you earned them will appear here.',
  loading: 'Checking your achievements…',
  unavailable: 'Your achievements could not be loaded. You can still return to Today.',
  retry: 'Try again',
  off: 'Progress recording is off for this account.',
}

export const fi: Record<keyof typeof en, string> = {
  today: 'Tänään',
  heading: 'Saavutukseni',
  onGoal: 'Tämän taidon saavutukset',
  total: 'Kokemuspisteet',
  points: '{{points}} XP',
  gain: '+10 XP',
  improvement: 'Ratkaisin itse',
  improvementReason:
    'Aiemmin sait apua. Nyt ratkaisit samanlaisen tehtävän ilman matematiikan vihjettä.',
  correction: 'Perustelin korjaukseni',
  correctionReason:
    'Korjasit virheen ja perustelit, miten samankokoisten kokonaisten osia verrataan.',
  recall: 'Kertaus onnistui {{days}} päivän kuluttua.',
  empty: 'Täällä näet saavutuksesi ja miten ansaitsit ne.',
  loading: 'Tarkistetaan saavutuksia…',
  unavailable: 'Saavutuksia ei voitu ladata. Voit silti palata tämän päivän tehtäviin.',
  retry: 'Yritä uudelleen',
  off: 'Edistymistä ei tallenneta tällä tilillä.',
}
