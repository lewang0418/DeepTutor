import { ExerciseWorkspace } from '@/features/school-learning/lessons/ExerciseWorkspace'

export default async function Learn({ params }: { params: Promise<{ sessionId: string }> }) {
  const { sessionId } = await params
  return <ExerciseWorkspace key={sessionId} sessionId={sessionId} />
}
