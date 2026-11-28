import { z } from 'zod';

import { api } from './common';

const QUESTIONS_URL = `/api/hoagie/questions`;

const QuestionSchema = z.object({
	// Define the schema based on the backend model
	id: z.number(),
	// Author's user id. null on anonymous posts, unless you wrote it.
	user: z.number().nullable(),
	title: z.string(),
	// Tag names, e.g. ["Exams", "Career"]. GET /tags lists the ones that exist.
	tags: z.array(z.string()),
	course: z.string().nullable(),
	details: z.string(),
	created_at: z.string(),
	updated_at: z.string(),
	hearts: z.number().min(0),
	views: z.number().min(0),
	is_anonymous: z.boolean(),
	answer_count: z.number(),
	// Whether the signed-in user hearted this. Defaults to false if the backend doesn't send it.
	is_hearted: z.boolean().default(false),
});

type Question = z.infer<typeof QuestionSchema>;

type QuestionPayload = {
	title: string;
	/** Tag names, e.g. ["Exams"]. */
	tags: string[];
	course: string | null;
	details: string;
	is_anonymous: boolean;
};

// The question list is paginated: 20 per page, newest first.
const QuestionPageSchema = z.object({
	count: z.number(),
	next: z.string().nullable(),
	previous: z.string().nullable(),
	results: z.array(QuestionSchema),
});

export type QuestionPage = {
	questions: Question[];
	/** Total number of questions across all pages. */
	count: number;
	hasMore: boolean;
};

export async function getQuestionsPage(page: number = 1): Promise<QuestionPage | null> {
	// GET /questions?page={page}
	try {
		const response = await fetch(`${QUESTIONS_URL}?page=${page}`, api.get());

		if (!response.ok) {
			console.error('Failed to fetch questions:', response.status, response.statusText);
			return null;
		}

		const data = await response.json();
		const parsed = QuestionPageSchema.safeParse(data);

		if (!parsed.success) {
			console.error('Failed to parse questions:', parsed.error.issues);
			return null;
		}

		return {
			questions: parsed.data.results,
			count: parsed.data.count,
			hasMore: parsed.data.next !== null,
		};
	} catch (error) {
		console.error('Error fetching questions:', error);
		return null;
	}
}

export async function createNewQuestion(payload: QuestionPayload): Promise<Question | null> {
	// POST /questions
	try {
		const response = await fetch(QUESTIONS_URL, api.post(payload));

		if (!response.ok) {
			console.error('Failed to create question:', response.status, response.statusText);
			return null;
		}

		const data = await response.json();
		const parsed = QuestionSchema.safeParse(data);

		if (!parsed.success) {
			console.error('Failed to parse created question:', parsed.error.issues);
			return null;
		}

		return parsed.data;
	} catch (error) {
		console.error('Error creating question:', error);
		return null;
	}
}

export async function getQuestionDetails(questionId: string): Promise<Question | null> {
	// GET /questions/{questionId}
	try {
		const response = await fetch(buildQuestionDetailsUrl(questionId), api.get());

		if (!response.ok) {
			console.error(
				`Failed to fetch question ${questionId}:`,
				response.status,
				response.statusText
			);
			return null;
		}

		const data = await response.json();
		const parsed = QuestionSchema.safeParse(data);

		if (!parsed.success) {
			console.error(`Failed to parse question ${questionId}:`, parsed.error.issues);
			return null;
		}

		return parsed.data;
	} catch (error) {
		console.error(`Error fetching question ${questionId}:`, error);
		return null;
	}
}

export async function updateQuestionDetails(
	questionId: string,
	payload: QuestionPayload
): Promise<Question | null> {
	// PUT /questions/{questionId}
	try {
		const response = await fetch(buildQuestionDetailsUrl(questionId), api.put(payload));

		if (!response.ok) {
			console.error(
				`Failed to update question ${questionId}:`,
				response.status,
				response.statusText
			);
			return null;
		}

		const data = await response.json();
		const parsed = QuestionSchema.safeParse(data);

		if (!parsed.success) {
			console.error(`Failed to parse updated question ${questionId}:`, parsed.error.issues);
			return null;
		}

		return parsed.data;
	} catch (error) {
		console.error(`Error updating question ${questionId}:`, error);
		return null;
	}
}

export async function deleteQuestion(questionId: string): Promise<boolean> {
	// DELETE /questions/{questionId}
	try {
		const response = await fetch(buildQuestionDetailsUrl(questionId), api.delete());

		if (response.status !== 204) {
			console.error(
				`Failed to delete question ${questionId}:`,
				response.status,
				response.statusText
			);
			return false;
		}

		return true;
	} catch (error) {
		console.error(`Error deleting question ${questionId}:`, error);
		return false;
	}
}

// Matches the backend response: {"views": <updated_count>}
const QuestionViewResponseSchema = z.object({
	views: z.number().min(0),
});

type QuestionViewResponse = z.infer<typeof QuestionViewResponseSchema>;

export async function addQuestionView(questionId: string): Promise<QuestionViewResponse | null> {
	// POST /questions/{questionId}/view
	try {
		const response = await fetch(`${buildQuestionDetailsUrl(questionId)}/view`, api.post());

		if (!response.ok) {
			console.error(
				`Failed to count a view of question ${questionId}:`,
				response.status,
				response.statusText
			);
			return null;
		}

		const data = await response.json();
		const parsed = QuestionViewResponseSchema.safeParse(data);

		if (!parsed.success) {
			console.error(
				`Failed to parse view count for question ${questionId}:`,
				parsed.error.issues
			);
			return null;
		}

		return parsed.data;
	} catch (error) {
		console.error(`Error counting a view of question ${questionId}:`, error);
		return null;
	}
}

function buildQuestionDetailsUrl(questionId: string): string {
	const encodedQuestionId = encodeURIComponent(questionId.toString());
	return `${QUESTIONS_URL}/${encodedQuestionId}`;
}
