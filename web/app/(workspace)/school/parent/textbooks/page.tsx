import { Suspense } from 'react'
import { Textbooks } from '@/features/school-learning/textbooks/Textbooks'

export default function TextbooksPage() {
  return (
    <Suspense>
      <Textbooks />
    </Suspense>
  )
}
