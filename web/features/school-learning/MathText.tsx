const names: Record<string, string> = {
  '½': 'yksi puolikas',
  '⅓': 'yksi kolmasosa',
  '¼': 'yksi neljäsosa',
  '⅕': 'yksi viidesosa',
  '⅙': 'yksi kuudesosa',
  '⅐': 'yksi seitsemäsosa',
  '⅛': 'yksi kahdeksasosa',
  '⅑': 'yksi yhdeksäsosa',
  '⅒': 'yksi kymmenesosa',
}
export function readMath(value: string) {
  return value
    .replace(/[½⅓¼⅕⅙⅐⅛⅑⅒]/g, symbol => names[symbol])
    .replace(/(\d+)\/(\d+)/g, '$1 jaettuna luvulla $2')
}

/** Keep the exact printed notation while giving each expression a spoken form. */
export function MathText({ value }: { value: string }) {
  const spoken = readMath(value)
  if (spoken === value) return <>{value}</>
  return (
    <>
      <span aria-hidden="true">{value}</span>
      <span className="sr-only">{spoken}</span>
    </>
  )
}
