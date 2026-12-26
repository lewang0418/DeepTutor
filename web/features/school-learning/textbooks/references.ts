// Only numbers a parent explicitly expected are checked for gaps.
export function parseReferences(text: string): number[] | null {
  if (!text.trim()) return []
  const result = new Set<number>()
  for (const entry of text.split(',')) {
    const match = /^([1-9]\d{0,3})(?:\s*[-–]\s*([1-9]\d{0,3}))?$/.exec(entry.trim())
    if (!match) return null
    const from = Number(match[1]),
      to = Number(match[2] ?? match[1])
    if (to < from || to - from >= 1000) return null
    for (let i = from; i <= to; i++) result.add(i)
    if (result.size > 1000) return null
  }
  return [...result].sort((a, b) => a - b)
}
