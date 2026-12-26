import { Recommendations } from '@/features/school-learning/insights/Recommendations'

export default async function RecommendationsPage({
  searchParams,
}: {
  searchParams: Promise<{ student?: string | string[] }>
}) {
  const { student } = await searchParams
  return <Recommendations studentId={typeof student === 'string' ? student : ''} />
}
