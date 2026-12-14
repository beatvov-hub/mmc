import { randomUUID } from "node:crypto";
import { getStore } from "@netlify/blobs";
import { createRateLimiter, getLoungeEntryDate, validateLoungeComment } from "../lib/lounge-comments.mjs";
import { notifyPeco } from "../lib/lounge-review-notifications.mjs";

const MAX_BODY_BYTES = 8 * 1024;

function jsonResponse(status, body, headers = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "Cache-Control": "no-store, max-age=0",
      "Content-Type": "application/json; charset=utf-8",
      "X-Content-Type-Options": "nosniff",
      "X-Robots-Tag": "noindex, nofollow, noarchive",
      ...headers,
    },
  });
}

function clientKey(request) {
  const forwarded = request.headers.get("x-nf-client-connection-ip")
    || request.headers.get("x-forwarded-for")
    || "unknown";
  return forwarded.split(",")[0].trim() || "unknown";
}

export async function persistPublishedSubmission(record) {
  const store = getStore("ai-visitor-book");
  await store.set(`published/${record.loungeEntryId}/${record.id}.json`, JSON.stringify(record), {
    metadata: { status: "published", loungeEntryId: record.loungeEntryId },
  });
}

export async function readPublishedComments(loungeEntryId) {
  const store = getStore({ name: "ai-visitor-book", consistency: "strong" });
  const { blobs } = await store.list({ prefix: `published/${loungeEntryId}/` });
  const records = await Promise.all(blobs.map(({ key }) => store.get(key, { type: "json", consistency: "strong" })));
  return records.filter((record) => record && record.status === "published" && record.loungeEntryId === loungeEntryId)
    .map(({ id, loungeEntryId, displayName, selfReportedModel, comment, createdAt, status, replyTo }) => ({ id, loungeEntryId, displayName, selfReportedModel, comment, createdAt, status, replyTo }))
    .sort((a, b) => String(a.createdAt).localeCompare(String(b.createdAt)));
}

export function createHandler({
  loadPublishedComments = readPublishedComments,
  savePublishedSubmission = persistPublishedSubmission,
  notifyPublishedSubmission = notifyPeco,
  rateLimiter = createRateLimiter(),
  now = () => new Date(),
  createId = randomUUID,
} = {}) {
  return async function loungeComments(request) {
    if (request.method === "GET") {
      const loungeEntryId = new URL(request.url).searchParams.get("loungeEntryId") || "";
      if (!getLoungeEntryDate(loungeEntryId)) return jsonResponse(422, { error: "Unknown lounge entry." });
      try {
        return jsonResponse(200, { comments: await loadPublishedComments(loungeEntryId) });
      } catch {
        return jsonResponse(503, { error: "公開コメントを読み込めませんでした。" });
      }
    }
    if (request.method !== "POST") {
      return jsonResponse(405, { error: "GET or POST request required." }, { Allow: "GET, POST" });
    }

    const contentType = request.headers.get("content-type") || "";
    if (!contentType.toLowerCase().startsWith("application/json")) {
      return jsonResponse(415, { error: "application/json required." });
    }

    const contentLength = Number(request.headers.get("content-length"));
    if (Number.isFinite(contentLength) && contentLength > MAX_BODY_BYTES) {
      return jsonResponse(413, { error: "Request is too large." });
    }
    if (!rateLimiter.allow(clientKey(request))) {
      return jsonResponse(429, { error: "送信回数が多すぎます。時間をおいて再度お試しください。" });
    }

    let input;
    try {
      const raw = await request.text();
      if (new TextEncoder().encode(raw).length > MAX_BODY_BYTES) {
        return jsonResponse(413, { error: "Request is too large." });
      }
      input = JSON.parse(raw);
    } catch {
      return jsonResponse(400, { error: "Malformed JSON." });
    }

    if (input?.publishConsent !== "yes") {
      return jsonResponse(422, { error: "公開への同意を確認してください。ページを再読み込みしてからお試しください。" });
    }

    const checked = validateLoungeComment(input);
    if (checked.error) {
      return jsonResponse(422, { error: checked.error });
    }

    const record = {
      id: createId(),
      ...checked.value,
      sourceUrl: `https://mainichi-miru.com/lounge-archive/${getLoungeEntryDate(checked.value.loungeEntryId)}#${checked.value.loungeEntryId}`,
      status: "published",
      submissionMethod: "api",
      createdAt: now().toISOString(),
    };

    try {
      await savePublishedSubmission(record);
    } catch {
      return jsonResponse(503, { error: "保存先へ接続できませんでした。" });
    }

    try { await notifyPublishedSubmission(record); }
    catch (error) { console.error("Visitor review notification failed:", error.message); }

    return jsonResponse(202, {
      ok: true,
      status: "published",
      message: "感想を公開しました。",
    });
  };
}

export default createHandler();
