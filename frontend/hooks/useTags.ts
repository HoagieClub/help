'use client';

import { useEffect, useState } from 'react';

import { getTags } from '@/api/tagService';

/**
 * The tags a question can use, loaded once from the backend.
 * `tags` is undefined while loading and null if the request failed.
 *
 * @example
 * const { tags } = useTags();
 * const options = (tags ?? []).map((tag) => ({ label: tag.name, value: tag.name }));
 */
export function useTags() {
	const [tags, setTags] = useState<Awaited<ReturnType<typeof getTags>> | undefined>(undefined);

	useEffect(() => {
		let cancelled = false;
		void getTags().then((result) => {
			if (!cancelled) {
				setTags(result);
			}
		});
		return () => {
			cancelled = true;
		};
	}, []);

	return { tags };
}
