"use strict";

const $ = (selector) => document.querySelector(selector);
const storageKey = "folio.chats.v1";
const promptField = $("#prompt");
const messages = $("#messages");
const requests = new Set();
const mobile = matchMedia("(max-width: 800px)");
const replyMarkdown =
  window.showdown &&
  new showdown.Converter({
    noHeaderId: true,
    requireSpaceBeforeHeadingText: true,
    strikethrough: true,
    tables: true,
  });

function loadSession() {
  try {
    const saved = JSON.parse(sessionStorage.getItem(storageKey));
    if (Array.isArray(saved?.chats)) return saved;
  } catch {
    // A tab can still chat when browser storage is unavailable.
  }
  return { chats: [], activeId: null, draft: "" };
}

const session = loadSession();

function saveSession() {
  try {
    sessionStorage.setItem(storageKey, JSON.stringify(session));
  } catch {
    $(".sidebar-footer small").textContent = "Available until refresh";
  }
}

function activeChat() {
  return session.chats.find((chat) => chat.id === session.activeId);
}

function setMenu(open) {
  $(".workspace").classList.toggle("menu-open", open);
  $(".backdrop").hidden = !open;
  $(".menu-button").setAttribute("aria-expanded", String(open));
  $("main").inert = open;
  if (open) $(".close-menu").focus();
}

function selectChat(id) {
  session.activeId = id;
  setMenu(false);
  saveSession();
  render();
  if (mobile.matches) $(".menu-button").focus();
  else promptField.focus();
}

function renderHistory() {
  const history = $("#history");
  history.replaceChildren();
  if (!session.chats.length) {
    const empty = document.createElement("p");
    empty.className = "history-empty";
    empty.textContent = "No conversations yet";
    history.append(empty);
  }
  for (const chat of session.chats) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "history-link";
    button.title = chat.title;
    if (chat.id === session.activeId)
      button.setAttribute("aria-current", "page");
    const label = document.createElement("span");
    label.textContent = chat.title;
    button.append($(".breadcrumb-icon").cloneNode(true), label);
    button.addEventListener("click", () => selectChat(chat.id));
    history.append(button);
  }
}

function addMessage(role, text, waiting = false) {
  const article = document.createElement("article");
  article.className = "message " + role + (waiting ? " waiting" : "");
  const speaker = document.createElement("h2");
  speaker.className = "speaker";
  speaker.textContent = role === "user" ? "You" : "Folio";
  const body = document.createElement("div");
  body.className = "body";
  if (
    role === "assistant" &&
    !waiting &&
    replyMarkdown &&
    window.DOMPurify?.isSupported
  ) {
    body.classList.add("markdown");
    const html = replyMarkdown.makeHtml(text);
    body.append(
      DOMPurify.sanitize(html, {
        ALLOWED_TAGS: [
          "p",
          "br",
          "hr",
          "h1",
          "h2",
          "h3",
          "h4",
          "h5",
          "h6",
          "strong",
          "em",
          "del",
          "ul",
          "ol",
          "li",
          "blockquote",
          "pre",
          "code",
          "a",
          "img",
          "table",
          "thead",
          "tbody",
          "tr",
          "th",
          "td",
        ],
        ALLOWED_ATTR: ["href", "title", "src", "alt", "start"],
        ALLOW_DATA_ATTR: false,
        ALLOW_ARIA_ATTR: false,
        RETURN_DOM_FRAGMENT: true,
      }),
    );
  } else {
    body.textContent = text;
  }
  article.append(speaker, body);
  messages.append(article);
}

function updateComposer() {
  promptField.style.height = "auto";
  promptField.style.height = promptField.scrollHeight + "px";
  $("#send-button").disabled =
    promptField.readOnly || !promptField.value.trim();
}

function render() {
  const chat = activeChat();
  const busy = requests.has(chat?.id);
  $("#welcome").hidden = Boolean(chat);
  messages.hidden = !chat;
  $("#chat-title").textContent = chat?.title || "New conversation";
  messages.replaceChildren();
  if (chat) {
    for (const turn of chat.turns) {
      addMessage("user", turn.question);
      addMessage("assistant", turn.answer);
    }
    if (busy) {
      addMessage("user", chat.draft);
      addMessage("assistant", "Thinking…", true);
    } else if (chat.error) {
      const error = document.createElement("p");
      error.className = "error";
      error.setAttribute("role", "alert");
      error.textContent = chat.error;
      messages.append(error);
    }
  }
  promptField.readOnly = busy;
  promptField.value = busy ? "" : (chat?.draft ?? session.draft);
  promptField.placeholder = busy ? "Waiting for a reply…" : "Message Folio…";
  updateComposer();
  renderHistory();
  $("#content").scrollTop = chat ? $("#content").scrollHeight : 0;
}

// async function requestAnswer(question, previousId) {
//   let response;
//   try {
//     response = await fetch("/v1/chatbot/generate_answer", {
//       method: "POST",
//       headers: { "Content-Type": "application/json" },
//       body: JSON.stringify({ input_text: question, previous_interaction_id: previousId }),
//       signal: AbortSignal.timeout(120000),
//     });
//   } catch (error) {
//     throw new Error(error.name === "TimeoutError"
//       ? "The reply took too long. Send your message again to retry."
//       : "Couldn’t reach the chat server. Check your connection and send again.");
//   }
//   if (!response.ok) {
//     throw new Error(response.status === 429
//       ? "Too many requests. Wait a moment, then send again."
//       : "The server couldn’t generate a reply. Your message is ready to send again.");
//   }
//   const answer = await response.json().catch(() => null);
//   if (typeof answer?.output_text !== "string" || !answer.output_text.trim()) {
//     throw new Error("The server returned an empty or unreadable reply. Please send again.");
//   }
//   return answer;
// }

async function requestAnswer(question, oldPrompt = null, oldAnswer = null) {
  let response;
  try {
    response = await fetch("/v2/chatbot/generate_answer", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question: question,
        old_prompt: oldPrompt,
        old_answer: oldAnswer,
      }),
      signal: AbortSignal.timeout(120000),
    });
  } catch (error) {
    throw new Error(
      error.name === "TimeoutError"
        ? "The reply took too long. Send your message again to retry."
        : "Couldn’t reach the chat server. Check your connection and send again.",
    );
  }
  if (!response.ok) {
    throw new Error(
      response.status === 429
        ? "Too many requests. Wait a moment, then send again."
        : "The server couldn’t generate a reply. Your message is ready to send again.",
    );
  }
  const payload = await response.json().catch(() => null);
  const reply = payload?.generate_answer_response;
  if (typeof reply?.answer !== "string" || !reply.answer.trim()) {
    throw new Error(
      "The server returned an empty or unreadable reply. Please send again.",
    );
  }
  return reply;
}

async function sendMessage(text) {
  const question = text.trim();
  let chat = activeChat();
  if (!question || requests.has(chat?.id)) return;
  if (!chat) {
    const id = (session.chats[0]?.id ?? 0) + 1;
    chat = { id, turns: [], old_prompt: null, old_answer: null };
    session.chats.unshift(chat);
    session.activeId = id;
    session.draft = "";
  }
  if (!chat.turns.length)
    chat.title = question.replace(/\s+/g, " ").slice(0, 75);
  chat.draft = question;
  chat.error = "";
  requests.add(chat.id);
  saveSession();
  render();
  try {
    const reply = await requestAnswer(
      question,
      chat.old_prompt ?? null,
      chat.old_answer ?? null,
    );
    chat.turns.push({ question, answer: reply.answer });
    chat.old_prompt = reply.prompt;
    chat.old_answer = reply.answer;
    chat.draft = "";
  } catch (error) {
    chat.error = error.message;
  } finally {
    requests.delete(chat.id);
    saveSession();
    if (session.activeId === chat.id) render();
  }
}

$("#composer").addEventListener("submit", (event) => {
  event.preventDefault();
  void sendMessage(promptField.value);
});
promptField.addEventListener("input", () => {
  (activeChat() ?? session).draft = promptField.value;
  updateComposer();
});
window.addEventListener("pagehide", saveSession);
promptField.addEventListener("keydown", (event) => {
  if (
    event.key === "Enter" &&
    !event.shiftKey &&
    !event.isComposing &&
    event.keyCode !== 229
  ) {
    event.preventDefault();
    $("#composer").requestSubmit();
  }
});
for (const starter of document.querySelectorAll(".starter")) {
  starter.addEventListener("click", () => {
    promptField.focus();
    void sendMessage(starter.querySelector(".sample").textContent);
  });
}
$("#new-chat").addEventListener("click", () => selectChat(null));
$(".menu-button").addEventListener("click", () => setMenu(true));
function closeMenu() {
  setMenu(false);
  $(".menu-button").focus();
}
$(".close-menu").addEventListener("click", closeMenu);
$(".backdrop").addEventListener("click", closeMenu);
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && !$(".backdrop").hidden) closeMenu();
});
mobile.addEventListener("change", () => setMenu(false));
render();
