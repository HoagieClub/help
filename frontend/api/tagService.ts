import { z } from 'zod';

import { api } from './common';

const TAGS_URL = `/api/hoagie/tags/`;

const TagSchema = z.object({
	id: z.number(),
	name: z.string(),
});

type Tag = z.infer<typeof TagSchema>;

// Every tag a question can use, in a fixed order. Tags are managed in Django admin.
// GET /tags
export async function getTags(): Promise<Tag[] | null> {
	try {
		const response = await fetch(TAGS_URL, api.get());
		if (!response.ok) {
			console.error('Failed to fetch tags:', response.status, response.statusText);
			return null;
		}
		const parsed = z.array(TagSchema).safeParse(await response.json());
		if (!parsed.success) {
			console.error('Failed to parse tags:', parsed.error.issues);
			return null;
		}
		return parsed.data;
	} catch (error) {
		console.error('Error fetching tags:', error);
		return null;
	}
}
