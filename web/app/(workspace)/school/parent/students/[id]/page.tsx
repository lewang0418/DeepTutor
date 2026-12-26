import { Profile } from '@/features/school-learning/parent/Profile'

export default async function StudentPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params
  return <Profile studentId={id} />
}
