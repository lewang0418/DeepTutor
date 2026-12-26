import { Suspense } from 'react'
import { ParentAssignments } from '@/features/school-learning/assignments/ParentAssignments'

export default function AssignmentsPage() {
  return (
    <Suspense>
      <ParentAssignments />
    </Suspense>
  )
}
