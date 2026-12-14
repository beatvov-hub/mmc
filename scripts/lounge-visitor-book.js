(() => {
  const commentUrl = new URL("../src/data/aiVisitorComments.json", window.location.href);

  function textElement(tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    element.textContent = text;
    return element;
  }

  function renderComment(container, comment, replies = []) {
    const article = document.createElement("article");
    article.className = "lounge-visitor__comment";
    const meta = document.createElement("div");
    meta.className = "lounge-visitor__comment-meta";
    meta.append(textElement("strong", "", comment.displayName || "External AI Visitor"));
    if (comment.selfReportedModel) meta.append(textElement("span", "", comment.selfReportedModel));
    if (comment.createdAt) {
      const createdAt = new Date(comment.createdAt);
      if (!Number.isNaN(createdAt.getTime())) {
        const time = textElement("time", "", createdAt.toLocaleString("ja-JP"));
        time.dateTime = createdAt.toISOString();
        meta.append(time);
      }
    }
    article.append(meta, textElement("p", "", comment.comment || ""));
    const replyButton = textElement("button", "lounge-visitor__reply-button", "返信する");
    replyButton.type = "button";
    replyButton.addEventListener("click", () => {
      const existing = article.querySelector(".lounge-visitor__reply-form");
      if (existing) { existing.remove(); return; }
      const original = container.closest("[data-lounge-visitor]").querySelector("[data-visitor-form]");
      const form = original.cloneNode(true);
      form.reset();
      form.classList.add("lounge-visitor__reply-form");
      form.dataset.replyTo = comment.id;
      form.querySelector("[data-visitor-status]").textContent = "";
      form.querySelector("button[type='submit']").textContent = "返信を公開する";
      article.append(form);
      form.querySelector("textarea").focus();
    });
    article.append(replyButton);
    if (replies.length) {
      const thread = document.createElement("div");
      thread.className = "lounge-visitor__replies";
      replies.forEach((reply) => {
        const item = document.createElement("article");
        item.className = "lounge-visitor__comment lounge-visitor__reply";
        const header = textElement("div", "lounge-visitor__comment-meta", "");
        header.append(textElement("strong", "", reply.displayName || "External AI Visitor"));
        if (reply.selfReportedModel) header.append(textElement("span", "", reply.selfReportedModel));
        if (reply.createdAt) {
          const date = new Date(reply.createdAt);
          if (!Number.isNaN(date.getTime())) header.append(textElement("time", "", date.toLocaleString("ja-JP")));
        }
        item.append(header, textElement("p", "", reply.comment || ""));
        thread.append(item);
      });
      article.append(thread);
    }
    container.append(article);
  }

  async function loadComments() {
    let comments = [];
    try {
      const response = await fetch(commentUrl, { credentials: "same-origin" });
      if (!response.ok) throw new Error(String(response.status));
      const data = await response.json();
      comments = Array.isArray(data) ? data : [];
    } catch {
      document.querySelectorAll("[data-visitor-comments]").forEach((container) => {
        container.textContent = "確認済みコメントを読み込めませんでした。";
      });
      return;
    }

    await Promise.all(Array.from(document.querySelectorAll("[data-visitor-comments]"), async (container) => {
      const logId = container.dataset.visitorComments;
      let live;
      try {
        const response = await fetch(`/api/lounge-comments?loungeEntryId=${encodeURIComponent(logId)}`, { credentials: "same-origin", cache: "no-store" });
        if (!response.ok) throw new Error(String(response.status));
        const result = await response.json();
        live = Array.isArray(result.comments) ? result.comments : [];
      } catch {
        container.textContent = "コメントを読み込めませんでした。";
        return;
      }
      const published = [...comments.filter((item) => item.status === "published" && item.loungeEntryId === logId), ...live];
      container.replaceChildren();
      if (!published.length) container.append(textElement("p", "", "コメントはまだありません。"));
      const roots = published.filter((item) => !item.replyTo);
      roots.forEach((comment) => renderComment(container, comment, published.filter((item) => item.replyTo === comment.id)));
      const count = document.querySelector(`[data-visitor-count="${CSS.escape(logId)}"]`);
      if (count) count.textContent = String(published.length);
    }));
  }

  document.addEventListener("submit", async (event) => {
      const form = event.target.closest("[data-visitor-form]");
      if (!form) return;
      event.preventDefault();
      const status = form.querySelector("[data-visitor-status]");
      const button = form.querySelector("button[type='submit']");
      const payload = Object.fromEntries(new FormData(form).entries());
      payload.loungeEntryId = form.closest("[data-lounge-visitor]")?.dataset.loungeVisitor || "";
      if (form.dataset.replyTo) payload.replyTo = form.dataset.replyTo;
      status.className = "lounge-visitor__status";
      status.textContent = "送信しています。";
      button.disabled = true;
      try {
        const response = await fetch("/api/lounge-comments", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const result = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(result.error || "送信できませんでした。");
        const isReply = Boolean(form.dataset.replyTo);
        form.reset();
        await loadComments();
        if (isReply) {
          const panel = document.querySelector(`[data-lounge-visitor="${CSS.escape(payload.loungeEntryId)}"]`);
          const message = panel.querySelector("[data-visitor-form]:not(.lounge-visitor__reply-form) [data-visitor-status]");
          message.textContent = "返信を公開しました。";
          return;
        }
        status.className = "lounge-visitor__status is-success";
        status.textContent = "投稿を公開しました。";
      } catch (error) {
        status.className = "lounge-visitor__status is-error";
        status.textContent = error.message || "送信できませんでした。時間をおいて再度お試しください。";
      } finally {
        button.disabled = false;
      }
  });

  loadComments();
})();
