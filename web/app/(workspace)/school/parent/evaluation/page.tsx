import { Evaluation } from '@/features/school-learning/mastery/Evaluation'

export default async function EvaluationPage({
  searchParams,
}: {
  searchParams: Promise<{ student?: string | string[] }>
}) {
  const { student } = await searchParams
  return <Evaluation studentId={typeof student === 'string' ? student : ''} />
}
