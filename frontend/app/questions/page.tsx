'use client';

import { useEffect, useState } from 'react';

import Link from 'next/link';

import { getQuestionsPage } from '@/api/questionService';
import { QuestionCard } from '@/components/question/QuestionCard';
import {
	Button,
	EmptyState,
	FilterGroup,
	Message,
	PageHeader,
	Spinner,
	Stack,
} from '@/components/ui';
import { formatTimePassed } from '@/lib/format';

type Question = NonNullable<Awaited<ReturnType<typeof getQuestionsPage>>>['questions'][number];
type Sort = 'recent' | 'popular';

const SORTS: { value: Sort; label: string }[] = [
	{ value: 'recent', label: 'Recent' },
	{ value: 'popular', label: 'Popular' },
];

export default function QAPage() {
	const [questions, setQuestions] = useState<Question[] | null | undefined>(undefined);
	// The list loads 20 at a time; "Load more" fetches the next page.
	const [page, setPage] = useState(1);
	const [hasMore, setHasMore] = useState(false);
	const [loadingMore, setLoadingMore] = useState(false);
	const [loadMoreFailed, setLoadMoreFailed] = useState(false);
	// TODO: the sort doesn't change the list yet.
	const [sort, setSort] = useState<Sort>('recent');

	useEffect(() => {
		void (async () => {
			const first = await getQuestionsPage(1);
			setQuestions(first?.questions ?? null);
			setHasMore(first?.hasMore ?? false);
		})();
	}, []);

	async function loadMore() {
		setLoadingMore(true);
		setLoadMoreFailed(false);
		const next = await getQuestionsPage(page + 1);
		if (next) {
			setQuestions((previous) => [...(previous ?? []), ...next.questions]);
			setHasMore(next.hasMore);
			setPage(page + 1);
		} else {
			setLoadMoreFailed(true);
		}
		setLoadingMore(false);
	}

	return (
		<div className='mx-auto max-w-3xl px-4 py-8'>
			<Stack gap='6'>
				<PageHeader
					title='Q&A'
					description='Ask questions, share knowledge, help classmates'
					action={
						<Button variant='success' asChild>
							<Link href='/questions/ask'>Ask Question</Link>
						</Button>
					}
				/>
				<FilterGroup
					label='Sort questions'
					options={SORTS}
					value={sort}
					onChange={setSort}
				/>

				{questions === undefined && <Spinner label='Loading questions…' />}
				{questions === null && (
					<Message variant='error'>
						Couldn’t load questions. Please refresh to try again.
					</Message>
				)}
				{questions?.length === 0 && (
					<EmptyState title='No questions found' description='Be the first to ask!' />
				)}
				{questions && questions.length > 0 && (
					<Stack gap='4'>
						{questions.map((q) => (
							<QuestionCard
								key={q.id}
								title={q.title}
								meta={[
									q.is_anonymous ? 'Anonymous' : `User ${q.user}`,
									formatTimePassed(q.created_at),
								]}
								course={q.course}
								tags={q.tags}
								views={q.views}
								answers={q.answer_count}
								href={`/questions/${q.id}`}
							/>
						))}
						{loadMoreFailed && (
							<Message variant='error'>
								Couldn’t load more questions. Please try again.
							</Message>
						)}
						{hasMore && (
							<Button variant='secondary' onClick={loadMore} disabled={loadingMore}>
								{loadingMore ? 'Loading…' : 'Load more'}
							</Button>
						)}
					</Stack>
				)}
			</Stack>
		</div>
	);
}
